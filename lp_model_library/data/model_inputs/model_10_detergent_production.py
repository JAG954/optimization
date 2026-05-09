from .common import constraint, continuous_integrality, make_model, nonnegative_bounds


def build_model():
    variables = ["n", "s", "u", "b", "d"]
    constraints = [
        constraint("npw_production_balance", {"n": 1, "s": -1, "u": -1}, "=", 0),
        constraint("detergent_npw_requirement", {"u": 1, "b": 1, "d": -0.1}, "=", 0),
        constraint("npw_production_capacity", {"n": 1}, "<=", 10000),
        constraint("detergent_production_capacity", {"d": 1}, "<=", 120000),
    ]
    return make_model(
        model_id=10,
        name="Detergent Production",
        problem_class="LP",
        data_status="complete",
        sense="max",
        variables=variables,
        objective={
            "sense": "max",
            "coefficients": {"s": 0.80, "d": 0.10, "n": -0.50, "b": -1.20},
            "constant": 0.0,
        },
        constraints=constraints,
        bounds=nonnegative_bounds(variables),
        integrality=continuous_integrality(),
        notes=["The detergent objective coefficient nets 0.70 selling price and 0.60 non-NPW production cost."],
    )
