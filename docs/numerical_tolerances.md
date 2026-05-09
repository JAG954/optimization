# Numerical Tolerances

Linear programming solvers, in-house and commercial alike, operate in
floating-point arithmetic. Comparison against zero or against another
solver's output therefore requires explicit tolerance choices. This
document records the defaults used across the repository.

## Categories

| Tolerance | Symbol | Default | Used by |
| --------- | ------ | ------- | ------- |
| Modeling | `tol_model` | `1e-9` | `detect_redundant_rows` row-norm test |
| Feasibility | `tol_feas` | `1e-9` (simplex), `1e-8` (IPM) | Phase I / Phase II nonnegativity, IPM stopping |
| Optimality (reduced-cost positivity) | `tol_opt` | `1e-9` | Simplex entering-variable test |
| Complementarity | `tol_comp` | `1e-8` | IPM stopping (`mu <= tol`) |
| Numerical zero | `tol_zero` | `1e-12` | Tikhonov regularisation, fraction-to-boundary floor |
| Cross-solver objective | `obj_tol` | `1e-6` | `gurobi_utils.compare_solutions` |
| Cross-solver variable | `var_tol` | `1e-6` (simplex), `1e-4` (IPM) | `gurobi_utils.compare_solutions` |

All of these are exposed as named keyword arguments where they
appear, so callers can tighten or loosen them per problem.

## Why several tolerances?

Different parts of the algorithm answer different mathematical
questions:

- **Modeling tolerance.** Decides whether two rows of the augmented
  constraint matrix `[A | b]` lie in the same span. Should be loose
  enough to absorb floating-point Gram–Schmidt noise but tight enough
  to catch genuine duplicates.
- **Feasibility tolerance.** Decides whether `A x = b` and `x >= 0`
  are satisfied. Typically `1e-9` for direct methods (simplex), looser
  for iterative methods because of accumulated round-off.
- **Optimality tolerance.** Decides when the simplex's reduced costs
  certify optimality. Together with feasibility tolerance, this fixes
  the "slop" allowed in the KKT conditions for the discrete pivot
  algorithm.
- **Complementarity tolerance.** For IPM, the duality gap `x^T s / n`
  is bounded above by this number at the stopping iterate. The
  problem must permit such a gap; some highly degenerate LPs require
  loosening.
- **Numerical zero / regularisation.** A safety floor below which a
  matrix element is treated as zero, and a small Tikhonov term added
  to ill-conditioned normal equations.
- **Cross-solver tolerances.** Used by
  `gurobi_utils.compare_solutions`. Objective values from two solvers
  rarely agree to more than `1e-6` for medium LPs; full primal vectors
  agree even less when the optimum face is non-trivial. Variable
  comparisons should therefore be looser than objective comparisons.

## Why tolerance-based comparisons are required

Even for an LP with exact rational data, simplex and IPM produce
floating-point solutions that:

- May land on different vertices of the optimal face when multiple
  optima exist.
- Carry residuals whose norm scales with the conditioning of the
  basis or the central-path Newton system.
- Inherit small drifts from internal scaling and presolve steps that
  may differ between solvers.

Equality comparisons of objective values or variables across solvers
will fail on essentially every non-trivial LP. The right test is
"agreement within tolerance", which is what `compare_solutions`
implements.
