from .common import constraint, continuous_integrality, make_model, nonnegative_bounds


def build_model():
    variables = ["x_corn", "x_tankage", "x_alfalfa"]
    constraints = [
        constraint(
            "carbohydrates_min",
            {"x_corn": 90, "x_tankage": 20, "x_alfalfa": 40},
            ">=",
            200,
        ),
        constraint(
            "protein_min",
            {"x_corn": 30, "x_tankage": 80, "x_alfalfa": 60},
            ">=",
            180,
        ),
        constraint(
            "vitamins_min",
            {"x_corn": 10, "x_tankage": 20, "x_alfalfa": 50},
            ">=",
            150,
        ),
    ]
    return make_model(
        model_id=2,
        name="Pig Farming",
        problem_class="LP",
        data_status="complete",
        sense="min",
        variables=variables,
        objective={
            "sense": "min",
            "coefficients": {"x_corn": 35, "x_tankage": 30, "x_alfalfa": 25},
            "constant": 0.0,
        },
        constraints=constraints,
        bounds=nonnegative_bounds(variables),
        integrality=continuous_integrality(),
        notes=[],
    )

