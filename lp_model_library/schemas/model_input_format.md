# Model Input Consumption Format

Algorithm adapters should consume these dictionaries by converting
named variables into ordered matrix positions.

Recommended adapter workflow:

1. Reject models with `data_status == "partial"` unless missing data
   have been supplied and a complete model has been rebuilt.
2. If a model has `variants`, choose one variant dictionary and consume
   that variant as the runnable model.
3. Read `variables` in order and build a name-to-index mapping.
4. Build objective vector `c` from `objective["coefficients"]`, using
   zero for variables absent from the objective.
5. Convert maximization models to minimization if the target algorithm
   assumes minimization.
6. Split constraints into equality and inequality matrices:
   `A_eq`, `b_eq`, `A_ub`, `b_ub`.
7. Convert `">="` constraints by multiplying both sides by `-1` if the
   target standard form only accepts `"<="`.
8. Preserve the variable-name mapping for solution reporting.
9. Pass `bounds` through to solvers that support variable bounds; for
   standard-form solvers, convert finite upper bounds into explicit
   constraints.
10. Treat `integrality` as metadata unless the adapter is explicitly
    building an integer or mixed-integer model.

Complete models are intended to be usable by future simplex,
interior-point, and Gurobi verification utilities. Partial models are
schema-valid records of the formulation structure, but they are
non-runnable until their missing data tables are added.

