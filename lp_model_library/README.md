# LP Model Library

This folder contains structured linear-programming model inputs, not
solver implementations. Each model file exposes `build_model()` and
returns a plain Python dictionary with variables, objective
coefficients, constraints, bounds, integrality metadata, source
attribution, and data-completeness status.

Complete models can be passed to future simplex, interior-point, or
Gurobi verification adapters after those adapters convert the named
variables into matrix form. Partial models are intentionally
non-runnable until their missing data tables are supplied; they still
record variable structure, known constraints, and the missing-data list
needed to finish the formulation.

The formulations are adapted into a reusable input schema from the
public University of Washington Math 407 LP model index:
<https://sites.math.washington.edu/~burke/crs/407/models/>. Full
problem statements are not copied here.

## Layout

```text
lp_model_library/
  README.md
  models_manifest.md
  schemas/
    lp_schema.md
    model_input_format.md
  data/
    model_inputs/
      common.py
      model_01_product_manufacturing.py
      ...
      model_29_post_office_problem.py
  notebooks/
    model_01_product_manufacturing.ipynb
    ...
    model_29_post_office_problem.ipynb
  tests/
    test_model_input_shapes.py
    test_model_metadata.py
    test_notebook_model_consistency.py
```

## Model Formulation Notebooks

Each model in the library has a corresponding notebook in
`lp_model_library/notebooks/`.

Every notebook includes:

- the cited source,
- the original problem data and requirements,
- a complete algebraic formulation in the canonical coefficient schema,
- model classification,
- executable Python initialization of the canonical model object.

The notebooks are intended to make the modeling assumptions and
mathematical structure auditable before any solver is applied.

Model 27 data is initialized directly in the Model 27 model input
module. No external CSV is required for Model 27.

## Usage

```python
from lp_model_library.data.model_inputs.model_02_pig_farming import build_model

model = build_model()
print(model["variables"])
print(model["constraints"])
```

Adapters should reject `data_status == "partial"` unless the caller
has supplied the missing data and rebuilt the model.

# LP Model Library

This directory contains a structured library of linear-programming model inputs designed for solver development, numerical verification, and optimization-method benchmarking. The library is intentionally separate from the solver implementations: its role is to provide clean, auditable LP formulations that can be passed into custom simplex, interior-point, or commercial-solver verification pipelines.

Each model file exposes a `build_model()` function that returns a plain Python dictionary containing variables, objective coefficients, constraints, bounds, integrality metadata, source attribution, and data-completeness status. This keeps the model layer lightweight, transparent, and easy to inspect without requiring a modeling package or solver-specific API.

The formulations are adapted into a reusable coefficient schema from the public University of Washington Math 407 LP model index: <https://sites.math.washington.edu/~burke/crs/407/models/>. Full problem statements are not copied here; this library records structured formulations, source attribution, and implementation-ready model data.

## Purpose

This library supports three goals:

1. **Benchmarking optimization algorithms**: complete models can be converted into matrix form and used to test custom simplex and interior-point implementations.
2. **Commercial-solver verification**: model inputs can be passed to Gurobi-based adapters to compare custom solver results against a production-grade optimization engine.
3. **Reproducible modeling practice**: each formulation is documented in both Python and notebook form so that assumptions, variables, constraints, and missing data are visible before any solver is applied.

The design favors clarity over abstraction. Models are stored as explicit dictionaries rather than hidden behind a solver framework, which makes the repository easier to audit, debug, and extend.

## Layout

```text
lp_model_library/
  README.md
  models_manifest.md
  schemas/
    lp_schema.md
    model_input_format.md
  data/
    model_inputs/
      common.py
      model_01_product_manufacturing.py
      ...
      model_29_post_office_problem.py
  notebooks/
    model_01_product_manufacturing.ipynb
    ...
    model_29_post_office_problem.ipynb
  tests/
    test_model_input_shapes.py
    test_model_metadata.py
    test_notebook_model_consistency.py
```

## Model Files

Each file in `data/model_inputs/` defines one numbered LP model. Complete models include enough numerical data to be converted directly into solver-ready arrays. Partial models preserve the known formulation structure but are marked non-runnable until the missing data tables are supplied.

Every model dictionary includes:

- model ID and name,
- source attribution,
- objective sense and coefficients,
- variable list,
- linear constraints,
- variable bounds,
- integrality metadata,
- data status,
- missing-data notes when applicable.

This separation is important because some public model descriptions rely on external tables. Rather than inventing coefficients, incomplete models are explicitly marked as `partial` and list the data required to complete them.

## Model Formulation Notebooks

Each model in the library has a corresponding notebook in `lp_model_library/notebooks/`.

Every notebook includes:

- source attribution,
- stated data and modeling requirements,
- decision-variable definitions,
- algebraic objective and constraints,
- model classification,
- executable Python initialization of the canonical model object.

The notebooks are intended to make the modeling assumptions and mathematical structure auditable before any solver is applied. They also provide a readable bridge between the algebraic formulation and the dictionary schema used by the solver adapters.

Model 27 data is initialized directly in the Model 27 model input module. No external CSV is required for Model 27.

## Validation

The library includes tests for structural consistency rather than solver correctness. These tests check that model files and notebooks follow the expected schema, expose required metadata, and avoid silently treating incomplete models as runnable.

Typical validation command:

```bash
python -m pytest lp_model_library/tests
```

These tests are useful before connecting new models to custom solvers because they catch schema drift, missing fields, invalid constraint senses, and notebook/model mismatches early.

## Usage

```python
from lp_model_library.data.model_inputs.model_02_pig_farming import build_model

model = build_model()
print(model["variables"])
print(model["constraints"])
```

Solver adapters should reject `data_status == "partial"` unless the caller has supplied the missing data and rebuilt the model. Complete models can be converted into arrays such as `c`, `A_eq`, `b_eq`, `A_ub`, `b_ub`, and bounds while preserving the variable-name mapping for readable output.

## Extension Notes

To add a new model:

1. Add a numbered model file under `data/model_inputs/`.
2. Expose a `build_model()` function using the shared schema.
3. Add a matching notebook under `notebooks/`.
4. Update `models_manifest.md`.
5. Run the library tests.

This makes the model library scalable without tying it to a specific solver implementation.