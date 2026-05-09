# optimization

Reusable Python implementations of linear optimization methods,
including a two-phase simplex method and a primal-dual interior
point method, with benchmark verification against Gurobi.

## Overview

This repository is a small portfolio of from-scratch linear-programming
solvers written for pedagogical clarity and reuse. Every method is
backed by:

- A reusable Python module (`simplex_method/simplex.py`,
  `interior_point_method/ipm.py`).
- A "from scratch" notebook with full algebraic formulation,
  derivation, and proof sketches.
- A worked example notebook on a small but non-trivial LP.
- A pytest suite covering structural cases (feasible, infeasible,
  unbounded, redundant) and a canonical-value regression test.
- Optional cross-checks against Gurobi.

## Implemented methods

| Method | Module | Key features |
| --- | --- | --- |
| Two-phase primal simplex | `simplex_method/simplex.py` | Phase I + II, Bland's rule, redundancy preprocessor, structured result object |
| Primal-dual interior point (Mehrotra) | `interior_point_method/ipm.py` | Predictor-corrector, fraction-to-boundary, normal-equations Newton solver, infeasible start |

## Repository structure

```
optimization/
  README.md                           (this file)
  requirements.txt                    core dependencies (Gurobi is optional)
  .gitignore

  simplex_method/
    README.md
    simplex.py                        reusable solver
    simplex_from_scratch.ipynb        derivation + proofs + sanity checks
    tests/
      test_simplex.py

  interior_point_method/
    README.md
    ipm.py                            reusable solver
    primal_dual_ipm_from_scratch.ipynb
    tests/
      test_ipm.py
      test_model_27.py                canonical-value regression test

  examples/
    README.md
    centralized_solver_comparison.ipynb  Model 17 + Model 27 benchmarks

  commercial_solver_verification/
    README.md
    gurobi_utils.py                   optional-dependency wrapper
    gurobi_verification_examples.ipynb

  lp_model_library/
    README.md                         29 LP model builders (Models 1–29)
    models_manifest.md
    data/
      model_inputs/                   one module per model (model_01.py … model_29.py)
    notebooks/                        one formulation notebook per model
    tests/
      test_model_input_shapes.py

  docs/
    numerical_tolerances.md
    references.md
```

## Verification approach

Every numerical result that can be verified is verified two ways:

1. The in-house solver runs on the LP and returns a primal solution
   plus structured status.
2. If `gurobipy` is installed, the same LP is also solved with
   Gurobi and the objective values are compared via
   `commercial_solver_verification.gurobi_utils.compare_solutions`.

Gurobi is **optional**. When it is unavailable, every verification
cell prints `Gurobi not available — verification skipped.` and the
notebook continues.

## Examples

All worked examples live in
[`examples/centralized_solver_comparison.ipynb`](examples/centralized_solver_comparison.ipynb).
The notebook solves two canonical LPs with both in-house solvers and
optional Gurobi verification:

- **Model 17 benchmark** — five material types, four suppliers,
  per-supplier capacity and per-type demand constraints.
- **Model 27 benchmark** — constrained 3-tap fit, with both
  Model 27(a) L1 and Model 27(b) L-infinity objectives.

## LP model library

`lp_model_library/` contains machine-readable input builders for
Models 1–29 from the University of Washington Math 407 LP collection.
Each builder returns a validated dictionary describing variables,
objective, constraints, and bounds. Models with missing tabular data
are marked `data_status: "partial"`. Model 27 data is initialized
directly in the Model 27 model input module. No external CSV is
required for Model 27.

## Installation

```bash
git clone <this repo>
cd optimization
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

`gurobipy` is **not** installed by `requirements.txt`. To enable
Gurobi cross-checks:

```bash
pip install gurobipy
```

A Gurobi license is required for non-trivial problem sizes.

## Running notebooks

```bash
jupyter lab        # or jupyter notebook
```

To execute a notebook headlessly:

```bash
jupyter nbconvert --execute simplex_method/simplex_from_scratch.ipynb --to notebook --inplace
jupyter nbconvert --execute interior_point_method/primal_dual_ipm_from_scratch.ipynb --to notebook --inplace
jupyter nbconvert --execute examples/centralized_solver_comparison.ipynb --to notebook --inplace
jupyter nbconvert --execute commercial_solver_verification/gurobi_verification_examples.ipynb --to notebook --inplace
```

## Running tests

```bash
python -m pytest
```

The Model 27 regression test asserts the canonical optimal
values (`L1 = 55/3`, `L_inf = 109/30`, all coefficients `1/3`) to
seven digits.

## Numerical tolerances

All solver tolerances are exposed as named arguments. The default
choices and the reasoning behind them are documented in
[docs/numerical_tolerances.md](docs/numerical_tolerances.md).

## References

Mathematical references are catalogued in
[docs/references.md](docs/references.md). Short citation tags such as
`[BT97]` and `[BJS10]` appear in the from-scratch notebooks.

## License

See [LICENSE](LICENSE).
