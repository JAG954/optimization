from .common import constraint, continuous_integrality, make_model, nonnegative_bounds


def build_model():
    farms = [1, 2, 3]
    crops = ["A", "B", "C"]
    acreage = {1: 400, 2: 600, 3: 450}
    base_water = {1: 1200, 2: 2200, 3: 1100}
    water_cost = {1: 50, 2: 60, 3: 70}
    crop_max = {"A": 500, "B": 700, "C": 350}
    water_use = {"A": 6, "B": 5, "C": 4}
    yield_per_acre = {"A": 50, "B": 100, "C": 75}

    variables = (
        [f"x_{i}_{j}" for i in farms for j in crops]
        + [f"u_{i}" for i in farms]
        + ["z_A1", "z_A2", "z_B1", "z_B2", "z_C1", "z_C2"]
    )
    constraints = []
    for i in farms:
        constraints.append(
            constraint(f"farm_{i}_land", {f"x_{i}_{j}": 1 for j in crops}, "<=", acreage[i])
        )
        constraints.append(
            constraint(
                f"farm_{i}_water",
                {**{f"x_{i}_{j}": water_use[j] for j in crops}, f"u_{i}": -1},
                "<=",
                base_water[i],
            )
        )

    constraints.append(
        constraint(
            "equal_land_fraction_1_2",
            {
                **{f"x_1_{j}": 600 for j in crops},
                **{f"x_2_{j}": -400 for j in crops},
            },
            "=",
            0,
        )
    )
    constraints.append(
        constraint(
            "equal_land_fraction_2_3",
            {
                **{f"x_2_{j}": 450 for j in crops},
                **{f"x_3_{j}": -600 for j in crops},
            },
            "=",
            0,
        )
    )

    for crop in crops:
        constraints.append(
            constraint(
                f"crop_{crop}_acreage_max",
                {f"x_{i}_{crop}": 1 for i in farms},
                "<=",
                crop_max[crop],
            )
        )
        constraints.append(
            constraint(
                f"crop_{crop}_sales_balance",
                {
                    f"z_{crop}1": 1,
                    f"z_{crop}2": 1,
                    **{f"x_{i}_{crop}": -yield_per_acre[crop] for i in farms},
                },
                "=",
                0,
            )
        )

    constraints += [
        constraint("crop_A_first_tier_limit", {"z_A1": 1}, "<=", 10000),
        constraint("crop_B_first_tier_limit", {"z_B1": 1}, "<=", 40000),
        constraint("crop_C_first_tier_limit", {"z_C1": 1}, "<=", 20000),
    ]

    objective_coefficients = {
        "z_A1": 25,
        "z_A2": 20,
        "z_B1": 15,
        "z_B2": 8,
        "z_C1": 45,
        "z_C2": 42,
        **{f"u_{i}": -water_cost[i] for i in farms},
    }

    return make_model(
        model_id=21,
        name="Crop Planning",
        problem_class="LP",
        data_status="complete",
        sense="max",
        variables=variables,
        objective={"sense": "max", "coefficients": objective_coefficients, "constant": 0.0},
        constraints=constraints,
        bounds=nonnegative_bounds(variables),
        integrality=continuous_integrality(),
        notes=["Tiered crop sales are represented with first-tier and second-tier sales variables."],
    )

