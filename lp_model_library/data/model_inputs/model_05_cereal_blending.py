from .common import constraint, continuous_integrality, make_model, nonnegative_bounds


def build_model():
    ingredients = [1, 2, 3, 4]
    cereals = [1, 2]
    variables = [f"x_{i}_{j}" for i in ingredients for j in cereals] + ["Y_1", "Y_2"]
    constraints = [
        constraint(
            "cereal_1_output",
            {"Y_1": 1, **{f"x_{i}_1": -1.05 for i in ingredients}},
            "=",
            0,
        ),
        constraint(
            "cereal_2_output",
            {"Y_2": 1, **{f"x_{i}_2": -1.05 for i in ingredients}},
            "=",
            0,
        ),
    ]
    return make_model(
        model_id=5,
        name="Cereal Blending",
        problem_class="LP",
        data_status="partial",
        sense="max",
        variables=variables,
        objective={"sense": "max", "coefficients": {}, "constant": 0.0},
        constraints=constraints,
        bounds=nonnegative_bounds(variables),
        integrality=continuous_integrality(),
        missing_data=[
            "ingredient costs c_i",
            "ingredient protein percentages P_i",
            "ingredient mineral/vitamin percentages M_i",
            "ingredient starch percentages S_i",
            "ingredient availabilities A_i",
        ],
        notes=[
            "Known output expansion equalities are included.",
            "Nutrient and availability constraints require the missing ingredient table.",
        ],
        parameter_definitions={
            "retention": {"protein": 0.97, "starch": 0.95, "mineral_vitamin": 0.90},
            "final_output_factor": 1.05,
            "cereal_1_requirements": {
                "protein_min_fraction": 0.22,
                "mineral_vitamin_min_fraction": 0.02,
                "starch_max_fraction": 0.30,
            },
            "cereal_2_requirements": {"starch_min_fraction": 0.30},
        },
        constraint_templates=[
            "x_i_1 + x_i_2 <= A_i for each ingredient i",
            "0.97 * sum_i P_i x_i_1 >= 0.22 Y_1",
            "0.90 * sum_i M_i x_i_1 >= 0.02 Y_1",
            "0.95 * sum_i S_i x_i_1 <= 0.30 Y_1",
            "0.95 * sum_i S_i x_i_2 >= 0.30 Y_2",
        ],
    )

