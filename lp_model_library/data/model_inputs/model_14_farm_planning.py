from .common import constraint, continuous_integrality, make_model, nonnegative_bounds


def build_model():
    variables = ["n", "q", "L_1", "L_2", "p_1", "p_2", "c_b", "h_1", "h_2"]
    constraints = [
        constraint("land_used_leased", {"n": 1, "q": 1, "L_1": -1, "L_2": -1}, "<=", 0),
        constraint("first_lease_tier", {"L_1": 1}, "<=", 600),
        constraint("maximum_leased_acres", {"L_1": 1, "L_2": 1}, "<=", 1000),
        constraint(
            "corn_feed_balance",
            {"n": -70, "q": -100, "p_1": 25, "p_2": 25, "c_b": -1},
            "<=",
            0,
        ),
        constraint("first_poultry_price_tier", {"p_1": 1}, "<=", 200),
        constraint("shed_capacity", {"p_1": 25, "p_2": 25}, "<=", 15000),
        constraint(
            "labor_available",
            {"n": 41, "q": 59, "p_1": 20, "p_2": 20, "h_1": -1, "h_2": -1},
            "<=",
            4000,
        ),
        constraint("first_hired_labor_tier", {"h_1": 1}, "<=", 3000),
    ]
    return make_model(
        model_id=14,
        name="Farm Planning",
        problem_class="LP",
        data_status="complete",
        sense="max",
        variables=variables,
        objective={
            "sense": "max",
            "coefficients": {
                "n": 155,
                "q": 215,
                "L_1": -5,
                "L_2": -8,
                "p_1": 112.5,
                "p_2": 97.5,
                "c_b": -3.5,
                "h_1": -3,
                "h_2": -6,
            },
            "constant": 0.0,
        },
        constraints=constraints,
        bounds=nonnegative_bounds(variables),
        integrality=continuous_integrality(),
        notes=["The objective expression has been expanded into linear coefficients."],
    )

