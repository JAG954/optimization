from .common import (
    constraint,
    make_model,
    nonnegative_bounds,
    optional_mixed_integer_integrality,
)


def build_model():
    variables = ["s", "c", "o", "d", "h", "w", "u"]
    constraints = [
        constraint("land", {"s": 1, "c": 1, "o": 1, "d": 1.5}, "<=", 125),
        constraint("capital", {"d": 1200, "h": 9}, "<=", 40000),
        constraint(
            "winter_labor",
            {"s": 20, "c": 35, "o": 10, "d": 100, "h": 0.6, "w": 1},
            "<=",
            3500,
        ),
        constraint(
            "summer_labor",
            {"s": 50, "c": 75, "o": 40, "d": 50, "h": 0.3, "u": 1},
            "<=",
            4000,
        ),
        constraint("hen_house_capacity", {"h": 1}, "<=", 3000),
        constraint("barn_capacity", {"d": 1}, "<=", 32),
    ]
    return make_model(
        model_id=18,
        name="Family Farm II",
        problem_class="LP",
        data_status="complete",
        sense="max",
        variables=variables,
        objective={
            "sense": "max",
            "coefficients": {"s": 500, "c": 750, "o": 350, "d": 1000, "h": 5, "w": 5, "u": 6},
            "constant": 0.0,
        },
        constraints=constraints,
        bounds=nonnegative_bounds(variables),
        integrality=optional_mixed_integer_integrality(
            ["d", "h"],
            "Default formulation is LP relaxation; enforce integer animal counts only if indivisibility is required.",
        ),
        notes=[],
    )

