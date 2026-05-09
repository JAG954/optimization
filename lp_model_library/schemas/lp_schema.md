# LP Dictionary Schema

Each model input file exposes:

```python
def build_model():
    return {...}
```

The returned object is a plain Python dictionary with these required
keys.

| Key | Meaning |
|---|---|
| `model_id` | Numeric model id, or a string such as `"27a"` for a variant. |
| `name` | Short model name. |
| `source` | Dictionary with `name`, `url`, and `citation_note`. |
| `problem_class` | Usually `"LP"`; optional integer cases are described in `integrality`. |
| `data_status` | `"complete"` when runnable with included data, else `"partial"`. |
| `sense` | Top-level objective sense, `"min"` or `"max"`; combined variant containers may use `None`. |
| `variables` | Ordered list of variable names. |
| `objective` | Dictionary with `sense`, `coefficients`, and `constant`. |
| `constraints` | List of linear constraint dictionaries. |
| `bounds` | Mapping from variable name to `{ "lb": value, "ub": value_or_None }`. |
| `integrality` | Dictionary describing default continuous relaxation and optional integer variables. |
| `missing_data` | Empty for complete models; nonempty list for partial models. |
| `notes` | Short implementation notes. |

Constraint dictionaries use this shape:

```python
{
    "name": "constraint_name",
    "coefficients": {"x_1": 1.0, "x_2": -2.0},
    "sense": "<=",
    "rhs": 10.0,
}
```

Allowed constraint senses are `"<="`, `">="`, and `"="`.

Objective dictionaries use this shape:

```python
{
    "sense": "min",
    "coefficients": {"x_1": 35, "x_2": 30},
    "constant": 0.0,
}
```

Optional fields include `parameter_definitions`, `constraint_templates`,
`data_file`, `source_data`, `benchmark_results`, and `variants`.
Partial models use these fields to document known structure without
fabricating unavailable coefficients.

Model 27 is a combined container with two complete variant dictionaries
under `variants`.

