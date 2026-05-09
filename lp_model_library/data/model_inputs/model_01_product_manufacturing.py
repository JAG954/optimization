from .common import (
    constraint,
    continuous_integrality,
    make_model,
    nonnegative_bounds,
)


def build_model():
    centers = [1, 2, 3]
    sizes = ["L", "M", "S"]
    profits = {"L": 12, "M": 10, "S": 9}
    capacity = {1: 550, 2: 750, 3: 275}
    water_available = {1: 10000, 2: 7000, 3: 4200}
    water_use = {"L": 21, "M": 17, "S": 9}
    demand = {"L": 700, "M": 900, "S": 340}

    variables = [f"x_{i}_{j}" for i in centers for j in sizes]
    constraints = []

    for i in centers:
        constraints.append(
            constraint(
                f"center_{i}_capacity",
                {f"x_{i}_{j}": 1 for j in sizes},
                "<=",
                capacity[i],
            )
        )
        constraints.append(
            constraint(
                f"center_{i}_water",
                {f"x_{i}_{j}": water_use[j] for j in sizes},
                "<=",
                water_available[i],
            )
        )

    for j in sizes:
        constraints.append(
            constraint(
                f"size_{j}_demand",
                {f"x_{i}_{j}": 1 for i in centers},
                "<=",
                demand[j],
            )
        )

    constraints.append(
        constraint(
            "equal_capacity_fraction_1_2",
            {
                **{f"x_1_{j}": 750 for j in sizes},
                **{f"x_2_{j}": -550 for j in sizes},
            },
            "=",
            0,
        )
    )
    constraints.append(
        constraint(
            "equal_capacity_fraction_2_3",
            {
                **{f"x_2_{j}": 275 for j in sizes},
                **{f"x_3_{j}": -750 for j in sizes},
            },
            "=",
            0,
        )
    )

    return make_model(
        model_id=1,
        name="Product Manufacturing",
        problem_class="LP",
        data_status="complete",
        sense="max",
        variables=variables,
        objective={
            "sense": "max",
            "coefficients": {f"x_{i}_{j}": profits[j] for i in centers for j in sizes},
            "constant": 0.0,
        },
        constraints=constraints,
        bounds=nonnegative_bounds(variables),
        integrality=continuous_integrality(),
        notes=["Equal production-capacity fractions are encoded as linear equalities."],
    )

