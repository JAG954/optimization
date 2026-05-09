# Simplex Method

Reusable two-phase primal simplex method for linear programs in
standard form

```
max  c^T x   s.t.  A x = b,  x >= 0
```

(`min` is supported via the `sense` argument).

## Files

| Path | Purpose |
| --- | --- |
| `simplex.py` | Reusable solver, redundancy preprocessor, inequality wrapper. |
| `simplex_from_scratch.ipynb` | Mathematical derivation, proofs, sanity checks. |
| `tests/test_simplex.py` | Pytest suite covering feasible, infeasible, unbounded, and redundant cases. |

## Features

- Phase I feasibility via artificial variables, with infeasibility
  detection from the Phase I optimum.
- Phase II optimisation with Bland's rule entering/leaving selection
  for cycling protection.
- Redundant equality constraints removed by Gram–Schmidt on
  `[A | b]` (function `detect_redundant_rows`).
- Status codes: `optimal`, `infeasible`, `unbounded`,
  `numerical_issue`, `max_iter_exceeded`.
- Returns a dataclass `SimplexResult` with primal solution,
  objective, basis, iteration counts, degenerate-pivot count, and
  list of dropped rows.
- All tolerances are exposed as named parameters; defaults are
  documented in `../docs/numerical_tolerances.md`.

## Quick start

```python
import numpy as np
from simplex_method.simplex import solve_inequality

res = solve_inequality(
    A_ub=np.array([[1.0, 1.0], [1.0, 3.0]]),
    b_ub=np.array([4.0, 6.0]),
    c=np.array([3.0, 2.0]),
    sense="max",
)
print(res.status, res.objective, res.x[:2])
```
