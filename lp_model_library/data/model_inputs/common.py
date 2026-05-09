"""Shared helpers for lightweight LP model-input dictionaries."""

SOURCE_NAME = "University of Washington Math 407 LP Models"
SOURCE_URL = "https://sites.math.washington.edu/~burke/crs/407/models/"
CITATION_NOTE = (
    "Formulation adapted from public LP model index; full problem statements "
    "are not copied."
)

VALID_DATA_STATUS = {"complete", "partial"}
ALLOWED_SENSES = {"<=", ">=", "="}

REQUIRED_MODEL_KEYS = {
    "model_id",
    "name",
    "source",
    "problem_class",
    "data_status",
    "sense",
    "variables",
    "objective",
    "constraints",
    "bounds",
    "integrality",
    "missing_data",
    "notes",
}


def make_source():
    return {
        "name": SOURCE_NAME,
        "url": SOURCE_URL,
        "citation_note": CITATION_NOTE,
    }


def nonnegative_bounds(variables):
    return {variable: {"lb": 0, "ub": None} for variable in variables}


def apply_upper_bounds(bounds, upper_bounds):
    updated = {name: dict(bound) for name, bound in bounds.items()}
    for variable, upper_bound in upper_bounds.items():
        updated[variable] = {"lb": updated.get(variable, {}).get("lb", 0), "ub": upper_bound}
    return updated


def continuous_integrality(note="LP relaxation is used by default."):
    return {
        "type": "continuous",
        "integer_variables": [],
        "note": note,
    }


def optional_integer_integrality(integer_variables, note):
    return {
        "type": "integer_optional",
        "integer_variables": list(integer_variables),
        "note": note,
    }


def optional_mixed_integer_integrality(integer_variables, note):
    return {
        "type": "mixed_integer_optional",
        "integer_variables": list(integer_variables),
        "note": note,
    }


def constraint(name, coefficients, sense, rhs):
    if sense not in ALLOWED_SENSES:
        raise ValueError(f"invalid constraint sense: {sense}")
    return {
        "name": name,
        "coefficients": dict(coefficients),
        "sense": sense,
        "rhs": rhs,
    }


def make_model(
    *,
    model_id,
    name,
    problem_class,
    data_status,
    sense,
    variables,
    objective,
    constraints,
    bounds,
    integrality,
    missing_data=None,
    notes=None,
    **extra_fields,
):
    model = {
        "model_id": model_id,
        "name": name,
        "source": make_source(),
        "problem_class": problem_class,
        "data_status": data_status,
        "sense": sense,
        "variables": list(variables),
        "objective": objective,
        "constraints": list(constraints),
        "bounds": dict(bounds),
        "integrality": integrality,
        "missing_data": list(missing_data or []),
        "notes": list(notes or []),
    }
    model.update(extra_fields)
    validate_basic_model_dict(model)
    return model


def validate_basic_model_dict(model):
    missing_keys = REQUIRED_MODEL_KEYS - set(model)
    if missing_keys:
        raise ValueError(f"model dictionary is missing keys: {sorted(missing_keys)}")
    if model["data_status"] not in VALID_DATA_STATUS:
        raise ValueError(f"invalid data_status: {model['data_status']}")
    if model["data_status"] == "partial" and not model["missing_data"]:
        raise ValueError("partial models must list missing_data")
    if model["sense"] not in {"min", "max", None}:
        raise ValueError(f"invalid model sense: {model['sense']}")
    objective = model["objective"]
    if objective.get("sense") not in {"min", "max", None}:
        raise ValueError(f"invalid objective sense: {objective.get('sense')}")
    for item in model["constraints"]:
        if item["sense"] not in ALLOWED_SENSES:
            raise ValueError(f"invalid constraint sense: {item['sense']}")
    return True
