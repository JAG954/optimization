"""Utilities for verifying custom LP solvers against Gurobi.

Gurobi is treated as an optional dependency. When ``gurobipy`` is not
installed, :func:`is_available` returns ``False`` and the helpers in
this module raise :class:`GurobiNotAvailable`. Notebook cells should
guard Gurobi-dependent steps with ``if gurobi_utils.is_available():``.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

import numpy as np


class GurobiNotAvailable(RuntimeError):
    """Raised when ``gurobipy`` is not installed or not licensed."""


def is_available() -> bool:
    """Return True if ``gurobipy`` can be imported in this environment."""
    try:
        import gurobipy  # noqa: F401
        return True
    except Exception:
        return False


@dataclass
class GurobiResult:
    status: str
    objective: Optional[float] = None
    x: Optional[np.ndarray] = None
    runtime: Optional[float] = None
    message: str = ""


def solve_standard_lp(
    A: np.ndarray,
    b: np.ndarray,
    c: np.ndarray,
    sense: str = "min",
    name: str = "lp",
    output_flag: int = 0,
) -> GurobiResult:
    """Solve ``opt c^T x  s.t.  A x = b, x >= 0`` with Gurobi."""
    if not is_available():
        raise GurobiNotAvailable("gurobipy is not available in this environment.")

    import gurobipy as gp
    from gurobipy import GRB

    A = np.asarray(A, dtype=float)
    b = np.asarray(b, dtype=float).reshape(-1)
    c = np.asarray(c, dtype=float).reshape(-1)
    m, n = A.shape

    model = gp.Model(name)
    model.Params.OutputFlag = output_flag
    x = model.addMVar(shape=n, lb=0.0, name="x")
    model.addConstr(A @ x == b, name="eq")
    if sense == "min":
        model.setObjective(c @ x, GRB.MINIMIZE)
    elif sense == "max":
        model.setObjective(c @ x, GRB.MAXIMIZE)
    else:
        raise ValueError("sense must be 'min' or 'max'")
    model.optimize()

    status_map = {
        GRB.OPTIMAL: "optimal",
        GRB.INFEASIBLE: "infeasible",
        GRB.UNBOUNDED: "unbounded",
    }
    status = status_map.get(model.Status, f"status_code_{model.Status}")
    if status != "optimal":
        return GurobiResult(status=status, runtime=model.Runtime)

    return GurobiResult(
        status="optimal",
        objective=float(model.ObjVal),
        x=np.array(x.X, dtype=float),
        runtime=float(model.Runtime),
    )


def compare_solutions(
    objective_a: float,
    objective_b: float,
    x_a: Optional[np.ndarray] = None,
    x_b: Optional[np.ndarray] = None,
    obj_tol: float = 1e-6,
    var_tol: float = 1e-6,
) -> dict:
    """Compare two LP solutions within absolute/relative tolerances.

    Returns a small report dictionary suitable for printing in
    notebooks.
    """
    obj_diff = abs(objective_a - objective_b)
    obj_rel = obj_diff / max(1.0, abs(objective_b))
    obj_match = obj_diff <= obj_tol or obj_rel <= obj_tol
    out = {
        "objective_a": float(objective_a),
        "objective_b": float(objective_b),
        "objective_abs_diff": float(obj_diff),
        "objective_rel_diff": float(obj_rel),
        "objective_match": bool(obj_match),
    }
    if x_a is not None and x_b is not None:
        x_a = np.asarray(x_a, dtype=float)
        x_b = np.asarray(x_b, dtype=float)
        if x_a.shape == x_b.shape:
            diff = np.linalg.norm(x_a - x_b, ord=np.inf)
            out["x_inf_norm_diff"] = float(diff)
            out["x_match"] = bool(diff <= var_tol)
        else:
            out["x_match"] = False
            out["x_inf_norm_diff"] = float("inf")
    return out
