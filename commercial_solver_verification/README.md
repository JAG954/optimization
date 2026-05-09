# Commercial Solver Verification

Utilities for cross-checking the in-house simplex and IPM
implementations against [Gurobi](https://www.gurobi.com), used here
as a commercial-solver benchmark.

## Optional dependency

`gurobipy` is **not** required for the rest of the repository to run.
Install it (and a Gurobi license) only if you want to execute the
verification cells. The helpers in `gurobi_utils.py` expose

- `is_available()` — returns `True` when `gurobipy` imports cleanly.
- `solve_standard_lp(A, b, c, sense=...)` — solve a standard-form LP
  with Gurobi, returning a `GurobiResult` dataclass.
- `compare_solutions(...)` — produce a small report comparing two
  objective values (and optionally solution vectors) within
  configurable tolerances.

When `gurobipy` is missing, every verification cell in the notebooks
prints `Gurobi not available — verification skipped.` and continues.

## Files

| Path | Purpose |
| --- | --- |
| `gurobi_utils.py` | Optional-dependency wrapper around Gurobi. |
| `gurobi_verification_examples.ipynb` | Pattern: solve once with the in-house solver, once with Gurobi, compare. |

## Tolerance defaults

See `../docs/numerical_tolerances.md`. The defaults used by
`compare_solutions` are

- `obj_tol = 1e-6` (absolute or relative)
- `var_tol = 1e-6` (infinity-norm of the difference)

For IPM comparisons a looser `var_tol` (e.g. `1e-4`) is appropriate
because optimal-face degeneracy can leave the IPM at a different
interior point than Gurobi's basis-restoration step.
