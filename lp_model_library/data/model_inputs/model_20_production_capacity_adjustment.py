from .common import constraint, continuous_integrality, make_model, nonnegative_bounds


def build_model():
    variables = ["x_1", "x_2", "x_3"]
    constraints = [
        constraint("milling_capacity", {"x_1": 9, "x_2": 3, "x_3": 5}, "<=", 500),
        constraint("lathe_capacity", {"x_1": 5, "x_2": 4}, "<=", 350),
        constraint("grinder_capacity", {"x_1": 3, "x_3": 2}, "<=", 150),
        constraint("product_3_demand_cap", {"x_3": 1}, "<=", 20),
    ]
    return make_model(
        model_id=20,
        name="Production Capacity Adjustment",
        problem_class="LP",
        data_status="complete",
        sense="max",
        variables=variables,
        objective={
            "sense": "max",
            "coefficients": {"x_1": 30, "x_2": 12, "x_3": 15},
            "constant": 0.0,
        },
        constraints=constraints,
        bounds=nonnegative_bounds(variables),
        integrality=continuous_integrality(),
        notes=[],
    )
