"""Two-phase primal simplex method for linear programs in standard form.

The standard form solved here is

    max  c^T x
    s.t. A x = b
         x >= 0

with A in R^{m x n}, b in R^m, c in R^n. Inequality LPs should be
converted to this form by introducing slack, surplus, and artificial
variables before calling :func:`solve`.

The implementation uses Bland's rule for cycling protection, supports
explicit detection of redundant equality constraints, and reports
status codes that distinguish optimal, infeasible, unbounded, and
numerical-issue outcomes.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional, Sequence

import numpy as np


STATUS_OPTIMAL = "optimal"
STATUS_INFEASIBLE = "infeasible"
STATUS_UNBOUNDED = "unbounded"
STATUS_NUMERICAL = "numerical_issue"
STATUS_MAX_ITER = "max_iter_exceeded"


@dataclass
class SimplexResult:
    status: str
    x: Optional[np.ndarray] = None
    objective: Optional[float] = None
    basis: Optional[list] = None
    iterations: int = 0
    degenerate_pivots: int = 0
    phase1_iterations: int = 0
    phase2_iterations: int = 0
    redundant_rows_removed: list = field(default_factory=list)
    message: str = ""


def detect_redundant_rows(
    A: np.ndarray,
    b: np.ndarray,
    tol: float = 1e-9,
) -> tuple[np.ndarray, np.ndarray, list[int], list[int]]:
    """Identify and drop linearly dependent rows of [A | b].

    Returns
    -------
    A_clean, b_clean : reduced system with full row rank
    kept_rows : indices of rows retained from the original system
    dropped_rows : indices of rows identified as redundant

    A row is considered redundant if its augmented row is in the
    row-span of the previously kept rows. If a row is in the span of
    the rows of A but b violates the implied combination, the system
    is infeasible; that case is signalled by raising ``ValueError``.
    """
    A = np.asarray(A, dtype=float)
    b = np.asarray(b, dtype=float).reshape(-1)
    m, n = A.shape

    kept: list[int] = []
    dropped: list[int] = []
    a_basis: list[np.ndarray] = []  # orthonormal basis of A-row span
    b_basis: list[float] = []        # corresponding b component (b along orthonormal direction)

    for i in range(m):
        a_row = A[i].copy()
        b_val = float(b[i])
        for k, q in enumerate(a_basis):
            proj = a_row @ q
            a_row = a_row - proj * q
            b_val = b_val - proj * b_basis[k]
        nrm = np.linalg.norm(a_row)
        if nrm > tol:
            a_basis.append(a_row / nrm)
            b_basis.append(b_val / nrm)
            kept.append(i)
        else:
            # A row lies in the span of previously kept A rows.
            # If the residual b is nonzero, the system is infeasible.
            if abs(b_val) > 1e-7 * max(1.0, abs(b[i])):
                raise ValueError(
                    f"Row {i} is linearly dependent on prior rows but "
                    f"b is inconsistent (residual {b_val}); "
                    "system is infeasible."
                )
            dropped.append(i)

    A_clean = A[kept]
    b_clean = b[kept]
    return A_clean, b_clean, kept, dropped


def _simplex_core(
    A: np.ndarray,
    b: np.ndarray,
    c: np.ndarray,
    basis: Sequence[int],
    max_iter: int,
    tol: float,
) -> tuple[str, Optional[np.ndarray], Optional[float], list[int], int, int]:
    """Inner simplex iteration. Maximizes c^T x.

    Returns ``(status, x, z, basis, iterations, degenerate_pivots)``.
    """
    A = np.asarray(A, dtype=float)
    b = np.asarray(b, dtype=float).reshape(-1)
    c = np.asarray(c, dtype=float).reshape(-1)
    m, n = A.shape
    basis = list(basis)
    degenerate = 0

    for it in range(max_iter):
        B = A[:, basis]
        try:
            B_inv = np.linalg.inv(B)
        except np.linalg.LinAlgError:
            return STATUS_NUMERICAL, None, None, basis, it, degenerate

        x_B = B_inv @ b
        if np.any(x_B < -tol):
            return STATUS_INFEASIBLE, None, None, basis, it, degenerate

        c_B = c[basis]
        lam = c_B @ B_inv
        reduced = c - lam @ A

        entering = [j for j in range(n) if reduced[j] > tol and j not in basis]
        if not entering:
            x = np.zeros(n)
            x[basis] = x_B
            return STATUS_OPTIMAL, x, float(c @ x), basis, it, degenerate

        # Bland's rule: smallest entering index
        j_enter = min(entering)
        d = B_inv @ A[:, j_enter]

        if np.all(d <= tol):
            return STATUS_UNBOUNDED, None, None, basis, it, degenerate

        ratios = np.full(m, np.inf)
        for i in range(m):
            if d[i] > tol:
                ratios[i] = x_B[i] / d[i]
        min_ratio = float(np.min(ratios))
        if not np.isfinite(min_ratio):
            return STATUS_UNBOUNDED, None, None, basis, it, degenerate

        tied = [i for i in range(m) if d[i] > tol and ratios[i] - min_ratio <= 1e-9]
        # Bland's rule among ties: leave the basic variable with smallest index.
        i_leave = min(tied, key=lambda i: basis[i])

        if min_ratio <= tol:
            degenerate += 1

        basis[i_leave] = j_enter

    return STATUS_MAX_ITER, None, None, basis, max_iter, degenerate


def solve(
    A: np.ndarray,
    b: np.ndarray,
    c: np.ndarray,
    sense: str = "max",
    max_iter: int = 5000,
    tol: float = 1e-9,
    redundancy_tol: float = 1e-9,
    remove_redundant: bool = True,
) -> SimplexResult:
    """Solve  (max | min) c^T x  subject to  A x = b,  x >= 0.

    Parameters
    ----------
    A, b, c : array_like
        Standard-form data. ``A`` should be (m, n), ``b`` shape (m,),
        ``c`` shape (n,).
    sense : {"max", "min"}
        Optimization sense. Internally minimization is solved by
        negating ``c``.
    max_iter : int
        Cap on simplex iterations (per phase).
    tol : float
        Tolerance for feasibility and reduced-cost positivity checks.
    redundancy_tol : float
        Threshold for declaring a row of ``[A | b]`` linearly
        dependent on the previously kept rows.
    remove_redundant : bool
        If True (default), preprocessor drops redundant equality
        constraints before Phase I.
    """
    if sense not in ("max", "min"):
        raise ValueError("sense must be 'max' or 'min'")

    A = np.asarray(A, dtype=float)
    b = np.asarray(b, dtype=float).reshape(-1)
    c = np.asarray(c, dtype=float).reshape(-1)

    if A.ndim != 2:
        raise ValueError("A must be 2-dimensional")
    if A.shape[0] != b.size:
        raise ValueError("A.shape[0] must equal len(b)")
    if A.shape[1] != c.size:
        raise ValueError("A.shape[1] must equal len(c)")

    # Make b nonnegative by row sign-flip (standard preprocessing).
    sign = np.where(b < 0, -1.0, 1.0)
    A = sign[:, None] * A
    b = sign * b

    dropped: list[int] = []
    if remove_redundant:
        try:
            A, b, _kept, dropped = detect_redundant_rows(A, b, tol=redundancy_tol)
        except ValueError as exc:
            return SimplexResult(
                status=STATUS_INFEASIBLE,
                message=str(exc),
                redundant_rows_removed=[],
            )

    m, n = A.shape

    # Phase I: minimize sum of artificials (i.e. maximize their negative).
    A_p1 = np.hstack([A, np.eye(m)])
    c_p1 = np.zeros(n + m)
    c_p1[n:] = -1.0
    basis_p1 = list(range(n, n + m))

    c_signed = c if sense == "max" else -c

    s1, x1, z1, basis1, it1, deg1 = _simplex_core(
        A_p1, b, c_p1, basis_p1, max_iter=max_iter, tol=tol,
    )
    if s1 != STATUS_OPTIMAL:
        return SimplexResult(
            status=STATUS_NUMERICAL,
            iterations=it1,
            degenerate_pivots=deg1,
            phase1_iterations=it1,
            redundant_rows_removed=dropped,
            message=f"Phase I returned {s1}",
        )
    if abs(z1) > 1e-7:
        return SimplexResult(
            status=STATUS_INFEASIBLE,
            iterations=it1,
            degenerate_pivots=deg1,
            phase1_iterations=it1,
            redundant_rows_removed=dropped,
            message="Phase I objective did not reach zero; LP is infeasible.",
        )

    # Drive out any artificials still in basis (rare after Phase I succeeds).
    cleaned_basis = list(basis1)
    for row, var in enumerate(list(basis1)):
        if var >= n:
            # Try to pivot in any non-artificial structural variable.
            B = A_p1[:, cleaned_basis]
            try:
                B_inv = np.linalg.inv(B)
            except np.linalg.LinAlgError:
                return SimplexResult(
                    status=STATUS_NUMERICAL,
                    iterations=it1,
                    phase1_iterations=it1,
                    redundant_rows_removed=dropped,
                    message="Singular basis after Phase I.",
                )
            replaced = False
            for j in range(n):
                if j in cleaned_basis:
                    continue
                col = B_inv @ A_p1[:, j]
                if abs(col[row]) > tol:
                    cleaned_basis[row] = j
                    replaced = True
                    break
            if not replaced:
                # The constraint is redundant and was not removed by the
                # preprocessor; the Phase I artificial stays at zero.
                pass

    basis2 = [v for v in cleaned_basis if v < n]
    # If artificials remain in basis (zero level), pad basis2 with valid
    # structural variables to keep dimension m. This fallback should be rare.
    if len(basis2) < m:
        for j in range(n):
            if j not in basis2:
                basis2.append(j)
                if len(basis2) == m:
                    break

    s2, x2, z2, basis2_out, it2, deg2 = _simplex_core(
        A, b, c_signed, basis2, max_iter=max_iter, tol=tol,
    )

    if s2 == STATUS_OPTIMAL:
        objective = z2 if sense == "max" else -z2
        return SimplexResult(
            status=STATUS_OPTIMAL,
            x=x2,
            objective=float(objective),
            basis=basis2_out,
            iterations=it1 + it2,
            degenerate_pivots=deg1 + deg2,
            phase1_iterations=it1,
            phase2_iterations=it2,
            redundant_rows_removed=dropped,
        )

    return SimplexResult(
        status=s2,
        basis=basis2_out,
        iterations=it1 + it2,
        degenerate_pivots=deg1 + deg2,
        phase1_iterations=it1,
        phase2_iterations=it2,
        redundant_rows_removed=dropped,
        message=f"Phase II returned {s2}",
    )


def solve_inequality(
    A_ub: Optional[np.ndarray] = None,
    b_ub: Optional[np.ndarray] = None,
    A_eq: Optional[np.ndarray] = None,
    b_eq: Optional[np.ndarray] = None,
    A_lb: Optional[np.ndarray] = None,
    b_lb: Optional[np.ndarray] = None,
    c: Optional[np.ndarray] = None,
    sense: str = "min",
    **kwargs,
) -> SimplexResult:
    """Convenience wrapper: convert an inequality LP to standard form.

    Solves

        opt  c^T x
        s.t. A_ub x <= b_ub
             A_eq x  = b_eq
             A_lb x >= b_lb
             x >= 0

    by adding slack/surplus variables (no artificials are added here;
    Phase I in :func:`solve` handles them).
    """
    blocks_A: list[np.ndarray] = []
    blocks_b: list[np.ndarray] = []
    n = c.size if c is not None else None

    if A_ub is not None and b_ub is not None and len(b_ub) > 0:
        m_ub = A_ub.shape[0]
        n = n or A_ub.shape[1]
        blocks_A.append(np.hstack([A_ub, np.eye(m_ub)]))
        blocks_b.append(np.asarray(b_ub, dtype=float))
    if A_eq is not None and b_eq is not None and len(b_eq) > 0:
        m_eq = A_eq.shape[0]
        n = n or A_eq.shape[1]
    if A_lb is not None and b_lb is not None and len(b_lb) > 0:
        m_lb = A_lb.shape[0]
        n = n or A_lb.shape[1]

    if n is None:
        raise ValueError("Could not infer number of variables n.")

    # We need to know the eventual width before stacking equalities/lb rows.
    extra_slack = 0
    if A_ub is not None and b_ub is not None:
        extra_slack += A_ub.shape[0]
    if A_lb is not None and b_lb is not None:
        extra_slack += A_lb.shape[0]
    total_n = n + extra_slack

    rows: list[np.ndarray] = []
    rhs: list[float] = []
    slack_offset = n

    if A_ub is not None and b_ub is not None and len(b_ub) > 0:
        m_ub = A_ub.shape[0]
        block = np.zeros((m_ub, total_n))
        block[:, :n] = A_ub
        block[:, slack_offset:slack_offset + m_ub] = np.eye(m_ub)
        rows.append(block)
        rhs.extend(np.asarray(b_ub, dtype=float).tolist())
        slack_offset += m_ub

    if A_eq is not None and b_eq is not None and len(b_eq) > 0:
        m_eq = A_eq.shape[0]
        block = np.zeros((m_eq, total_n))
        block[:, :n] = A_eq
        rows.append(block)
        rhs.extend(np.asarray(b_eq, dtype=float).tolist())

    if A_lb is not None and b_lb is not None and len(b_lb) > 0:
        m_lb = A_lb.shape[0]
        block = np.zeros((m_lb, total_n))
        block[:, :n] = A_lb
        block[:, slack_offset:slack_offset + m_lb] = -np.eye(m_lb)
        rows.append(block)
        rhs.extend(np.asarray(b_lb, dtype=float).tolist())
        slack_offset += m_lb

    A_full = np.vstack(rows)
    b_full = np.asarray(rhs, dtype=float)
    c_full = np.zeros(total_n)
    c_full[:n] = c
    return solve(A_full, b_full, c_full, sense=sense, **kwargs)
