from .common import continuous_integrality, constraint, make_model, nonnegative_bounds


def build_model():
    variables = [f"x_{i}" for i in range(1, 15)]
    constraints = [constraint("total_diet_percent", {variable: 1 for variable in variables}, "=", 100)]
    return make_model(
        model_id=23,
        name="Diet Problem",
        problem_class="LP",
        data_status="partial",
        sense="min",
        variables=variables,
        objective={"sense": "min", "coefficients": {}, "constant": 0.0},
        constraints=constraints,
        bounds=nonnegative_bounds(variables),
        integrality=continuous_integrality(),
        missing_data=[
            "ingredient costs c_i",
            "protein percentages p_i",
            "fat percentages f_i",
            "fiber percentages b_i",
            "calcium percentages ca_i",
            "phosphorus percentages ph_i",
            "ingredient lower and upper bounds l_i, u_i",
            "ingredient group memberships G_g",
            "group lower and upper bounds L_g, U_g",
        ],
        notes=[
            "Variables are percentages of the final diet.",
            "A later data implementation must confirm whether nutrient coefficients are stored as percentages or decimals before multiplying by 100.",
        ],
        parameter_definitions={
            "nutrient_requirements": {
                "protein_min_percent": 20,
                "fat_min_percent": 3,
                "fiber_max_percent": 12,
                "calcium_min_percent": 1,
                "calcium_max_percent": 2,
                "phosphorus_min_percent": 0.6,
                "phosphorus_max_percent": 2,
                "calcium_at_least_phosphorus": True,
            }
        },
        constraint_templates=[
            "sum_i c_i x_i objective",
            "l_i <= x_i <= u_i",
            "L_g <= sum_{i in G_g} x_i <= U_g",
            "nutrient percentage restrictions listed in parameter_definitions",
        ],
    )

