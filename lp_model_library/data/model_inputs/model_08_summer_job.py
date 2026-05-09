from .common import (
    apply_upper_bounds,
    constraint,
    continuous_integrality,
    make_model,
    nonnegative_bounds,
)


def build_model():
    variables = ["x_1", "x_2"]
    bounds = apply_upper_bounds(nonnegative_bounds(variables), {"x_1": 1, "x_2": 1})
    constraints = [
        constraint("cash_available", {"x_1": 5000, "x_2": 4000}, "<=", 6000),
        constraint("time_available", {"x_1": 400, "x_2": 500}, "<=", 600),
    ]
    return make_model(
        model_id=8,
        name="Summer Job",
        problem_class="LP",
        data_status="complete",
        sense="max",
        variables=variables,
        objective={
            "sense": "max",
            "coefficients": {"x_1": 4500, "x_2": 5000},
            "constant": 0.0,
        },
        constraints=constraints,
        bounds=bounds,
        integrality=continuous_integrality(),
        notes=["Upper bounds encode that at most all of each venture can be accepted."],
    )

