"""Infeasible-start primal-dual interior point method (Mehrotra) for LPs.

Solves linear programs in standard form

    min  c^T x
    s.t. A x = b
         x >= 0

with primal slack ``x``, dual variables ``y``, and dual slack ``s``.
The KKT conditions are

    A x = b
    A^T y + s = c
    X S e = 0
    x, s >= 0

(``X = diag(x)``, ``S = diag(s)``, ``e`` is the vector of ones). The
algorithm follows Mehrotra's predictor-corrector formulation: at each
iterate, an affine direction is computed, used to choose a centering
parameter via ``sigma = (mu_aff / mu)^3``, and a corrector direction
adds the second-order term ``-DX_aff DS_aff e`` to the right-hand side.
The Newton system is reduced to normal equations
``A diag(x/s) A^T dy = rhs`` and solved with a small Tikhonov
regulariser as a fallback for ill-conditioned bases.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional

import numpy as np


STATUS_OPTIMAL = "optimal"
STATUS_MAX_ITER = "max_iter"
STATUS_STALL = "stall"
STATUS_NUMERICAL = "numerical_issue"


@dataclass
class IPMResult:
    status: str
    objective: Optional[float] = None
    primal_solution: Optional[np.ndarray] = None
    dual_solution: Optional[np.ndarray] = None
    dual_slack: Optional[np.ndarray] = None
    iterations: int = 0
    residual_history: list = field(default_factory=list)
    complementarity_history: list = field(default_factory=list)
    log: list = field(default_factory=list)
    message: str = ""


def _safe_solve(M: np.ndarray, rhs: np.ndarray, reg: float = 1e-12) -> np.ndarray:
    """Solve ``M dy = rhs`` with regularised fallback for near-singular ``M``."""
    try:
        return np.linalg.solve(M, rhs)
    except np.linalg.LinAlgError:
        Mr = M + reg * np.eye(M.shape[0])
        try:
            return np.linalg.solve(Mr, rhs)
        except np.linalg.LinAlgError:
            return np.linalg.lstsq(Mr, rhs, rcond=None)[0]


def _max_step(z: np.ndarray, dz: np.ndarray) -> float:
    """Largest ``alpha >= 0`` with ``z + alpha dz >= 0`` (cap at 1)."""
    neg = dz < 0
    if not np.any(neg):
        return 1.0
    return float(np.min(-z[neg] / dz[neg]))


def _fraction_to_boundary(z: np.ndarray, dz: np.ndarray, tau: float) -> float:
    """Fraction-to-boundary: ``min(1, tau * max_step(z, dz))``."""
    return min(1.0, tau * _max_step(z, dz))


def _newton_direction(
    A: np.ndarray,
    x: np.ndarray,
    y: np.ndarray,
    s: np.ndarray,
    r_p: np.ndarray,
    r_d: np.ndarray,
    rhs_c: np.ndarray,
    reg: float,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Solve the reduced Newton system for direction ``(dx, dy, ds)``.

    The KKT-Newton system is

        A dx              = -r_p
        A^T dy + ds       = -r_d
        S dx + X ds       = rhs_c

    Eliminating ``ds`` and ``dx`` yields ``A diag(x/s) A^T dy = rhs``.
    """
    inv_s = 1.0 / s
    D = x * inv_s  # diag(x/s)
    t = inv_s * (rhs_c + x * r_d)
    M = A @ (D[:, None] * A.T)
    rhs = -r_p - A @ t
    dy = _safe_solve(M, rhs, reg=reg)
    dx = D * (A.T @ dy) + t
    ds = -r_d - A.T @ dy
    return dx, dy, ds


def solve(
    A: np.ndarray,
    b: np.ndarray,
    c: np.ndarray,
    x0: Optional[np.ndarray] = None,
    max_iter: int = 100,
    tol: float = 1e-8,
    tau: float = 0.995,
    sigma_power: float = 3.0,
    reg: float = 1e-12,
    alpha_stall: float = 1e-14,
    eps_floor: float = 1e-16,
    store_iterates: bool = False,
) -> IPMResult:
    """Mehrotra primal-dual IPM for ``min c^T x  s.t.  A x = b, x >= 0``.

    Parameters
    ----------
    A, b, c : array_like
        Standard-form LP data.
    x0 : array_like, optional
        Strictly positive primal start. If omitted, a vector of ones is
        used.
    max_iter : int
        Cap on outer iterations.
    tol : float
        Stopping tolerance applied to relative primal residual,
        relative dual residual, and complementarity gap ``mu``.
    tau : float
        Fraction-to-boundary parameter, in (0, 1). Larger ``tau``
        permits more aggressive steps.
    sigma_power : float
        Exponent in Mehrotra's centering heuristic
        ``sigma = (mu_aff / mu)^sigma_power``.
    reg : float
        Tikhonov regularisation used inside ``_safe_solve`` if the
        normal-equations matrix is ill-conditioned.
    alpha_stall : float
        Minimum step size below which the iteration is declared
        stalled.
    eps_floor : float
        Numerical floor enforced on ``x`` and ``s`` after each step.
    store_iterates : bool
        If True, every iteration's ``(x, y, s)`` is appended to the
        log.
    """
    A = np.asarray(A, dtype=float)
    b = np.asarray(b, dtype=float).reshape(-1)
    c = np.asarray(c, dtype=float).reshape(-1)
    m, n = A.shape

    if x0 is None:
        x = np.ones(n, dtype=float)
    else:
        x = np.maximum(np.asarray(x0, dtype=float).copy(), 1e-2)
    y = np.zeros(m, dtype=float)
    s = np.maximum(np.ones(n, dtype=float), 1.0)

    bn = float(np.linalg.norm(b))
    cn = float(np.linalg.norm(c))

    log: list[dict] = []
    res_hist: list[tuple[float, float]] = []
    mu_hist: list[float] = []

    for k in range(max_iter + 1):
        r_p = A @ x - b
        r_d = A.T @ y + s - c
        rp_norm = float(np.linalg.norm(r_p))
        rd_norm = float(np.linalg.norm(r_d))
        mu = float(x @ s) / n
        obj = float(c @ x)

        res_hist.append((rp_norm, rd_norm))
        mu_hist.append(mu)

        row = {
            "iter": k,
            "obj": obj,
            "rp_norm": rp_norm,
            "rd_norm": rd_norm,
            "mu": mu,
            "min_x": float(np.min(x)),
            "min_s": float(np.min(s)),
            "sigma": 0.0,
            "alpha_p": 0.0,
            "alpha_d": 0.0,
        }
        if store_iterates:
            row["x"] = x.copy()
            row["y"] = y.copy()
            row["s"] = s.copy()
        log.append(row)

        primal_ok = rp_norm <= tol * (1.0 + bn)
        dual_ok = rd_norm <= tol * (1.0 + cn)
        comp_ok = mu <= tol
        if primal_ok and dual_ok and comp_ok:
            return IPMResult(
                status=STATUS_OPTIMAL,
                objective=obj,
                primal_solution=x,
                dual_solution=y,
                dual_slack=s,
                iterations=k,
                residual_history=res_hist,
                complementarity_history=mu_hist,
                log=log,
            )

        if k == max_iter:
            return IPMResult(
                status=STATUS_MAX_ITER,
                objective=obj,
                primal_solution=x,
                dual_solution=y,
                dual_slack=s,
                iterations=k,
                residual_history=res_hist,
                complementarity_history=mu_hist,
                log=log,
                message=f"Did not converge within {max_iter} iterations.",
            )

        # --- predictor (affine) ---
        rhs_aff = -x * s
        try:
            dx_aff, dy_aff, ds_aff = _newton_direction(
                A, x, y, s, r_p, r_d, rhs_aff, reg=reg,
            )
        except np.linalg.LinAlgError:
            return IPMResult(
                status=STATUS_NUMERICAL,
                objective=obj,
                primal_solution=x,
                dual_solution=y,
                dual_slack=s,
                iterations=k,
                residual_history=res_hist,
                complementarity_history=mu_hist,
                log=log,
                message="Newton system is numerically singular.",
            )

        alpha_aff_p = min(1.0, _max_step(x, dx_aff))
        alpha_aff_d = min(1.0, _max_step(s, ds_aff))
        x_aff = x + alpha_aff_p * dx_aff
        s_aff = s + alpha_aff_d * ds_aff
        mu_aff = float(x_aff @ s_aff) / n

        if mu > 0:
            sigma = float(min(1.0, max(0.0, (mu_aff / mu) ** sigma_power)))
        else:
            sigma = 0.0

        # --- corrector ---
        rhs_cc = -x * s - dx_aff * ds_aff + sigma * mu * np.ones(n)
        dx, dy, ds = _newton_direction(
            A, x, y, s, r_p, r_d, rhs_cc, reg=reg,
        )

        alpha_p = _fraction_to_boundary(x, dx, tau)
        alpha_d = _fraction_to_boundary(s, ds, tau)

        row.update({
            "sigma": sigma,
            "alpha_p": alpha_p,
            "alpha_d": alpha_d,
        })

        if alpha_p < alpha_stall and alpha_d < alpha_stall:
            return IPMResult(
                status=STATUS_STALL,
                objective=obj,
                primal_solution=x,
                dual_solution=y,
                dual_slack=s,
                iterations=k,
                residual_history=res_hist,
                complementarity_history=mu_hist,
                log=log,
                message="Step size below stall threshold.",
            )

        x = np.maximum(x + alpha_p * dx, eps_floor)
        y = y + alpha_d * dy
        s = np.maximum(s + alpha_d * ds, eps_floor)

    # unreachable — the loop returns inside the body above
    return IPMResult(status=STATUS_NUMERICAL, message="Loop exited unexpectedly.")


def display_log(log: list, every: int = 1, prec: int = 3) -> None:
    """Pretty-print the IPM iteration log."""
    fmt = f"{{:>{8 + prec}.{prec}e}}"
    cols = [
        ("iter", 4),
        ("obj", 12),
        ("||r_p||", 12),
        ("||r_d||", 12),
        ("mu", 12),
        ("sigma", 10),
        ("alpha_p", 10),
        ("alpha_d", 10),
        ("min(x)", 12),
        ("min(s)", 12),
    ]
    header = " | ".join(f"{name:>{w}s}" for name, w in cols)
    print(header)
    print("-" * len(header))
    for row in log:
        if row["iter"] % every != 0:
            continue
        parts = [
            f"{row['iter']:>4d}",
            fmt.format(row["obj"]),
            fmt.format(row["rp_norm"]),
            fmt.format(row["rd_norm"]),
            fmt.format(row["mu"]),
            fmt.format(row.get("sigma", 0.0)),
            fmt.format(row.get("alpha_p", 0.0)),
            fmt.format(row.get("alpha_d", 0.0)),
            fmt.format(row.get("min_x", 0.0)),
            fmt.format(row.get("min_s", 0.0)),
        ]
        print(" | ".join(parts))
