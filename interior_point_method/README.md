# Interior Point Method

Infeasible-start primal-dual interior point method (Mehrotra
predictor-corrector) for linear programs in standard form

```
min  c^T x   s.t.  A x = b,  x >= 0.
```

## Files

| Path | Purpose |
| --- | --- |
| `ipm.py` | Reusable IPM solver, helper routines, log printer. |
| `primal_dual_ipm_from_scratch.ipynb` | Derivation: KKT system, central path, Newton system, predictor–corrector, convergence. |
| `tests/test_ipm.py` | Generic LP unit tests. |
| `tests/test_model_27.py` | Canonical-value regression test. |

## Features

- Mehrotra predictor–corrector with affine + corrector + centering
  steps sharing the same factorisation of `A diag(x/s) A^T`.
- Tikhonov-regularised fallback solver for ill-conditioned bases.
- Fraction-to-boundary step rule with configurable `tau`.
- Stopping criterion based on relative primal/dual residuals and
  complementarity `mu`.
- Iteration log including objective, residual norms, `mu`, sigma,
  step sizes, and `min(x), min(s)`.
- Returns a dataclass `IPMResult` with primal solution, dual `y`,
  dual slack `s`, residual history, complementarity history, full
  log, and status code.

## Quick start

```python
import numpy as np
from interior_point_method.ipm import solve

A = np.array([[1.0, 1.0]])
b = np.array([1.0])
c = np.array([1.0, 1.0])

res = solve(A, b, c, max_iter=80, tol=1e-9)
print(res.status, res.objective, res.iterations)
```

## Canonical Model 27 Values

Model 27 data is initialized directly in the Model 27 model input
module. No external CSV is required for Model 27. The 12-period series
admits a closed-form optimum for both objectives studied in the
notebook:

| Objective | Optimal value | Optimal coefficients |
| --- | --- | --- |
| `L1`       | `55/3 ≈ 18.3333`   | `(1/3, 1/3, 1/3)` |
| `L_inf`    | `109/30 ≈ 3.6333`  | `(1/3, 1/3, 1/3)` |

`tests/test_model_27.py` asserts these values to seven
decimal digits.
