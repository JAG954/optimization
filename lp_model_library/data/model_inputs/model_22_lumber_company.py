from .common import continuous_integrality, constraint, make_model, nonnegative_bounds


def build_model():
    sources = [1, 2, 3]
    markets = [1, 2, 3, 4, 5]
    supply = {1: 10, 2: 20, 3: 15}
    demand = {1: 7, 2: 11, 3: 9, 4: 10, 5: 8}
    variables = [f"r_{i}_{j}" for i in sources for j in markets] + [
        f"s_{i}_{j}" for i in sources for j in markets
    ]
    constraints = []
    for i in sources:
        constraints.append(
            constraint(
                f"source_{i}_supply",
                {**{f"r_{i}_{j}": 1 for j in markets}, **{f"s_{i}_{j}": 1 for j in markets}},
                "<=",
                supply[i],
            )
        )
    for j in markets:
        constraints.append(
            constraint(
                f"market_{j}_demand",
                {**{f"r_{i}_{j}": 1 for i in sources}, **{f"s_{i}_{j}": 1 for i in sources}},
                ">=",
                demand[j],
            )
        )

    return make_model(
        model_id=22,
        name="Lumber Company",
        problem_class="LP",
        data_status="partial",
        sense="min",
        variables=variables,
        objective={"sense": "min", "coefficients": {}, "constant": 0.0},
        constraints=constraints,
        bounds=nonnegative_bounds(variables),
        integrality=continuous_integrality(),
        missing_data=[
            "rail shipment costs c^R_ij",
            "ship shipment costs c^S_ij",
            "ship investment coefficients k_ij",
            "list of infeasible ship routes",
        ],
        notes=["Known supply and demand constraints are included; cost, investment, and route-feasibility data are required before solving."],
        parameter_definitions={
            "annual_equivalent_investment_rate": 0.10,
            "total_ship_investment_budget": 6750,
        },
        constraint_templates=[
            "sum_i sum_j k_ij s_i_j <= 6750",
            "s_i_j = 0 for each infeasible ship route",
        ],
    )

