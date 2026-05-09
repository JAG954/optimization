from .common import constraint, continuous_integrality, make_model, nonnegative_bounds


def build_model():
    quarters = [1, 2, 3, 4]
    products = ["A", "N"]
    departments = ["P", "F"]
    variables = (
        [f"x_{p}_{t}" for p in products for t in quarters]
        + [f"I_{p}_{t}" for p in products for t in quarters]
        + [f"R_{d}_{t}" for d in departments for t in quarters]
        + [f"O_{d}_{t}" for d in departments for t in quarters]
        + [f"U_{d}_{t}" for d in departments for t in quarters]
        + [f"V_{d}_{t}" for d in departments for t in quarters]
    )
    constraints = []
    for t in quarters:
        constraints.append(
            constraint(
                f"department_P_hours_quarter_{t}",
                {f"x_A_{t}": 1, f"x_N_{t}": 1, f"R_P_{t}": -1, f"O_P_{t}": -1},
                "<=",
                0,
            )
        )
        constraints.append(
            constraint(
                f"department_F_hours_quarter_{t}",
                {f"x_A_{t}": 1, f"x_N_{t}": 1.5, f"R_F_{t}": -1, f"O_F_{t}": -1},
                "<=",
                0,
            )
        )
        for d in departments:
            constraints.append(
                constraint(
                    f"overtime_limit_{d}_quarter_{t}",
                    {f"O_{d}_{t}": 1, f"R_{d}_{t}": -0.5},
                    "<=",
                    0,
                )
            )
            prior_t = 4 if t == 1 else t - 1
            constraints.append(
                constraint(
                    f"regular_time_change_{d}_quarter_{t}",
                    {f"R_{d}_{t}": 1, f"R_{d}_{prior_t}": -1, f"U_{d}_{t}": -1, f"V_{d}_{t}": 1},
                    "=",
                    0,
                )
            )

    objective = {}
    for t in quarters:
        objective[f"I_A_{t}"] = 8
        objective[f"I_N_{t}"] = 7
        objective[f"R_P_{t}"] = 3
        objective[f"R_F_{t}"] = 2.5
        objective[f"O_P_{t}"] = 4.5
        objective[f"O_F_{t}"] = 3.5
        objective[f"U_P_{t}"] = 5
        objective[f"V_P_{t}"] = 5
        objective[f"U_F_{t}"] = 6
        objective[f"V_F_{t}"] = 6

    return make_model(
        model_id=25,
        name="Seasonal Production Planning",
        problem_class="LP",
        data_status="partial",
        sense="min",
        variables=variables,
        objective={"sense": "min", "coefficients": objective, "constant": 0.0},
        constraints=constraints,
        bounds=nonnegative_bounds(variables),
        integrality=continuous_integrality(),
        missing_data=["quarterly demands D_A,t and D_N,t"],
        notes=[
            "Known labor coefficients, overtime limits, regular-time cyclic change constraints, and cost coefficients are included.",
            "Inventory-balance constraints require quarterly demand data.",
        ],
        constraint_templates=[
            "I_p_t = I_p,t-1 + x_p_t - D_p_t for each product p and quarter t",
            "I_p_0 = I_p_4 for each product p",
        ],
    )

