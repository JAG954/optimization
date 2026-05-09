from .common import constraint, continuous_integrality, make_model, nonnegative_bounds


def build_model():
    shops = [1, 2, 3, 4]
    fertilizer_types = [1, 2, 3, 4, 5]
    demand = {1: 185, 2: 50, 3: 50, 4: 200, 5: 185}
    capacity = {1: 350, 2: 225, 3: 195, 4: 275}
    costs_by_type_shop = {
        1: {1: 45.0, 2: 42.5, 3: 47.5, 4: 41.3},
        2: {1: 13.9, 2: 17.8, 3: 19.9, 4: 12.5},
        3: {1: 29.9, 2: 31.0, 3: 24.0, 4: 31.2},
        4: {1: 31.9, 2: 35.0, 3: 32.5, 4: 29.8},
        5: {1: 9.9, 2: 12.3, 3: 12.4, 4: 11.0},
    }

    variables = [f"x_{i}_{j}" for i in shops for j in fertilizer_types]
    constraints = []
    for j in fertilizer_types:
        constraints.append(
            constraint(
                f"fertilizer_{j}_requirement",
                {f"x_{i}_{j}": 1 for i in shops},
                ">=",
                demand[j],
            )
        )
    for i in shops:
        constraints.append(
            constraint(
                f"shop_{i}_capacity",
                {f"x_{i}_{j}": 1 for j in fertilizer_types},
                "<=",
                capacity[i],
            )
        )

    return make_model(
        model_id=17,
        name="Model 17",
        problem_class="LP",
        data_status="complete",
        sense="min",
        variables=variables,
        objective={
            "sense": "min",
            "coefficients": {
                f"x_{i}_{j}": costs_by_type_shop[j][i]
                for i in shops
                for j in fertilizer_types
            },
            "constant": 0.0,
        },
        constraints=constraints,
        bounds=nonnegative_bounds(variables),
        integrality=continuous_integrality(),
        notes=["Complete coefficient table is embedded in this model input module."],
    )
