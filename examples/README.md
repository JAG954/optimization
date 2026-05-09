# Examples

This directory contains the main demonstration notebooks for the
`optimization` repository.

## Notebooks

| Notebook | Description |
| --- | --- |
| [`centralized_solver_comparison.ipynb`](centralized_solver_comparison.ipynb) | Solves the Model 17 benchmark and the Model 27 benchmark with both in-house solvers and optional Gurobi verification. Committed with outputs. |

## Solver coverage

Each canonical model is solved three ways:

1. **Custom simplex** (`simplex_method/simplex.py`) — two-phase primal
   simplex with Bland's rule and redundancy preprocessing.
2. **Custom primal-dual IPM** (`interior_point_method/ipm.py`) —
   Mehrotra predictor-corrector with infeasible start.
3. **Gurobi** (`commercial_solver_verification/gurobi_utils.py`) —
   optional commercial-solver baseline. Skipped gracefully when
   `gurobipy` is not installed.

## Models

Model inputs are loaded from `lp_model_library/data/model_inputs/`.
Model 27 data is initialized directly in the Model 27 model input
module. No external CSV is required for Model 27.

The mathematical derivations and proofs are in the from-scratch
notebooks within each solver package:

- [`simplex_method/simplex_from_scratch.ipynb`](../simplex_method/simplex_from_scratch.ipynb)
- [`interior_point_method/primal_dual_ipm_from_scratch.ipynb`](../interior_point_method/primal_dual_ipm_from_scratch.ipynb)
