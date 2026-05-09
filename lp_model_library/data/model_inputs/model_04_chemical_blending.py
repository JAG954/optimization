from .common import constraint, continuous_integrality, make_model, nonnegative_bounds


def build_model():
    variables = ["x_1", "x_2", "x_3", "B"]
    constraints = [
        constraint("raw_material_1", {"x_1": 9, "x_2": 6, "x_3": 4}, "<=", 200),
        constraint("raw_material_2", {"x_1": 5, "x_2": 8, "x_3": 11}, "<=", 400),
        constraint("fuel", {"x_1": 50, "x_2": 75, "x_3": 100}, "<=", 1850),
        constraint(
            "blend_output",
            {"B": 1, "x_1": -15, "x_2": -16, "x_3": -16},
            "=",
            0,
        ),
        constraint(
            "blend_ratio_5_to_2",
            {"x_1": -12, "x_2": 4, "x_3": -10},
            "=",
            0,
        ),
    ]
    return make_model(
        model_id=4,
        name="Chemical Blending",
        problem_class="LP",
        data_status="complete",
        sense="max",
        variables=variables,
        objective={"sense": "max", "coefficients": {"B": 1}, "constant": 0.0},
        constraints=constraints,
        bounds=nonnegative_bounds(variables),
        integrality=continuous_integrality(),
        notes=["The 5:2 blend ratio is encoded as 2*chemical_1 = 5*chemical_2."],
    )

