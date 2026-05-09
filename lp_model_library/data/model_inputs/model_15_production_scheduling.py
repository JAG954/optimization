from .common import constraint, continuous_integrality, make_model, nonnegative_bounds


def build_model():
    products = [1, 2]
    production_seasons = [1, 2, 3, 4]
    selling_seasons = [2, 3, 4, 5]
    variables = (
        [f"x_{p}_{t}" for p in products for t in production_seasons]
        + [f"y_{p}_{s}" for p in products for s in selling_seasons]
        + [f"I_{p}_{s}" for p in products for s in selling_seasons]
        + [f"N_{s}" for s in selling_seasons]
        + [f"P_{s}" for s in selling_seasons]
    )

    constraints = []
    for t in production_seasons:
        constraints.append(
            constraint(f"shop_1_capacity_season_{t}", {f"x_1_{t}": 5, f"x_2_{t}": 6}, "<=", 12000)
        )
        constraints.append(
            constraint(f"shop_2_capacity_season_{t}", {f"x_1_{t}": 3, f"x_2_{t}": 1}, "<=", 15000)
        )

    for p in products:
        constraints.append(
            constraint(
                f"inventory_balance_product_{p}_season_2",
                {f"I_{p}_2": 1, f"x_{p}_1": -1, f"y_{p}_2": 1},
                "=",
                0,
            )
        )
        for s in [3, 4, 5]:
            constraints.append(
                constraint(
                    f"inventory_balance_product_{p}_season_{s}",
                    {
                        f"I_{p}_{s}": 1,
                        f"I_{p}_{s - 1}": -1,
                        f"x_{p}_{s - 1}": -1,
                        f"y_{p}_{s}": 1,
                    },
                    "=",
                    0,
                )
            )

    for s in selling_seasons:
        constraints.append(
            constraint(
                f"premium_ad_minutes_season_{s}",
                {f"y_1_{s}": 1, f"y_2_{s}": 2, f"P_{s}": -1},
                "<=",
                0,
            )
        )
        constraints.append(
            constraint(
                f"nonpremium_ad_minutes_season_{s}",
                {f"y_1_{s}": 2.5, f"y_2_{s}": 4, f"N_{s}": -1},
                "<=",
                0,
            )
        )

    return make_model(
        model_id=15,
        name="Production Scheduling over Time",
        problem_class="LP",
        data_status="partial",
        sense="max",
        variables=variables,
        objective={"sense": "max", "coefficients": {}, "constant": 0.0},
        constraints=constraints,
        bounds=nonnegative_bounds(variables),
        integrality=continuous_integrality(),
        missing_data=[
            "selling prices v_ps",
            "non-premium advertising costs c^N_s",
            "premium advertising costs c^P_s",
            "non-premium advertising limits Nbar_s",
            "premium advertising limits Pbar_s",
        ],
        notes=[
            "Known production-capacity, inventory-flow, and advertising-time constraints are included.",
            "The objective and ad-cap constraints require the missing marketing table.",
        ],
        constraint_templates=["N_s <= Nbar_s", "P_s <= Pbar_s"],
    )

