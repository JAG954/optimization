from .common import constraint, continuous_integrality, make_model, nonnegative_bounds


def build_model():
    variables = (
        [f"A_{t}" for t in range(1, 5)]
        + [f"B_{t}" for t in range(1, 4)]
        + ["C", "D"]
        + [f"s_{t}" for t in range(1, 6)]
        + ["W"]
    )
    constraints = [
        constraint("year_1_cash", {"A_1": 1, "B_1": 1, "s_1": 1}, "=", 50000),
        constraint(
            "year_2_cash",
            {"A_2": 1, "B_2": 1, "C": 1, "s_2": 1, "s_1": -1},
            "=",
            0,
        ),
        constraint(
            "year_3_cash",
            {"A_3": 1, "B_3": 1, "s_3": 1, "s_2": -1, "A_1": -1.4},
            "=",
            0,
        ),
        constraint(
            "year_4_cash",
            {"A_4": 1, "s_4": 1, "s_3": -1, "A_2": -1.4, "B_1": -1.7},
            "=",
            0,
        ),
        constraint(
            "year_5_cash",
            {"D": 1, "s_5": 1, "s_4": -1, "A_3": -1.4, "B_2": -1.7},
            "=",
            0,
        ),
        constraint(
            "year_6_wealth",
            {
                "W": 1,
                "s_5": -1,
                "A_4": -1.4,
                "B_3": -1.7,
                "C": -1.9,
                "D": -1.3,
            },
            "=",
            0,
        ),
    ]
    return make_model(
        model_id=9,
        name="Investments over Time",
        problem_class="LP",
        data_status="complete",
        sense="max",
        variables=variables,
        objective={"sense": "max", "coefficients": {"W": 1}, "constant": 0.0},
        constraints=constraints,
        bounds=nonnegative_bounds(variables),
        integrality=continuous_integrality(),
        notes=[],
    )

