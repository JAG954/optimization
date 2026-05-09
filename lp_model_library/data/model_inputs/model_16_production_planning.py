from .common import constraint, continuous_integrality, make_model, nonnegative_bounds


def build_model():
    plants = [1, 2, 3]
    sizes = ["L", "M", "S"]
    profit = {"L": 385, "M": 330, "S": 275}
    capacity = {1: 750, 2: 900, 3: 450}
    storage_capacity = {1: 13000, 2: 12000, 3: 5000}
    storage_required = {"L": 20, "M": 15, "S": 12}
    forecast = {"L": 900, "M": 1200, "S": 750}
    variables = [f"x_{i}_{j}" for i in plants for j in sizes]

    constraints = []
    for i in plants:
        constraints.append(
            constraint(f"plant_{i}_capacity", {f"x_{i}_{j}": 1 for j in sizes}, "<=", capacity[i])
        )
        constraints.append(
            constraint(
                f"plant_{i}_storage",
                {f"x_{i}_{j}": storage_required[j] for j in sizes},
                "<=",
                storage_capacity[i],
            )
        )
    for j in sizes:
        constraints.append(
            constraint(f"size_{j}_sales_forecast", {f"x_{i}_{j}": 1 for i in plants}, "<=", forecast[j])
        )
    constraints.append(
        constraint(
            "equal_capacity_fraction_1_2",
            {
                **{f"x_1_{j}": 900 for j in sizes},
                **{f"x_2_{j}": -750 for j in sizes},
            },
            "=",
            0,
        )
    )
    constraints.append(
        constraint(
            "equal_capacity_fraction_2_3",
            {
                **{f"x_2_{j}": 450 for j in sizes},
                **{f"x_3_{j}": -900 for j in sizes},
            },
            "=",
            0,
        )
    )

    return make_model(
        model_id=16,
        name="Production Planning",
        problem_class="LP",
        data_status="complete",
        sense="max",
        variables=variables,
        objective={
            "sense": "max",
            "coefficients": {f"x_{i}_{j}": profit[j] for i in plants for j in sizes},
            "constant": 0.0,
        },
        constraints=constraints,
        bounds=nonnegative_bounds(variables),
        integrality=continuous_integrality(),
        notes=["Equal plant-capacity usage percentages are encoded as linear equalities."],
    )

