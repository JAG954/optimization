from .common import constraint, continuous_integrality, make_model, nonnegative_bounds


def build_model():
    months = list(range(1, 13))
    high_capacity_months = {10, 11, 12, 1, 2, 3}
    regular_capacity = {t: 1200 if t in high_capacity_months else 800 for t in months}
    overtime_capacity = {t: 600 if t in high_capacity_months else 500 for t in months}
    variables = (
        [f"r_{t}" for t in months]
        + [f"o_{t}" for t in months]
        + [f"s_{t}" for t in months]
        + [f"I_{t}" for t in months]
    )
    constraints = []
    for t in months:
        if t == 1:
            coefficients = {"I_1": 1, "r_1": -1, "o_1": -1, "s_1": 1}
            rhs = 50
        else:
            coefficients = {
                f"I_{t}": 1,
                f"I_{t - 1}": -1,
                f"r_{t}": -1,
                f"o_{t}": -1,
                f"s_{t}": 1,
            }
            rhs = 0
        constraints.append(constraint(f"inventory_balance_month_{t}", coefficients, "=", rhs))
        constraints.append(
            constraint(f"regular_capacity_month_{t}", {f"r_{t}": 1}, "<=", regular_capacity[t])
        )
        constraints.append(
            constraint(f"overtime_capacity_month_{t}", {f"o_{t}": 1}, "<=", overtime_capacity[t])
        )
    constraints.append(constraint("final_inventory_min", {"I_12": 1}, ">=", 50))

    return make_model(
        model_id=28,
        name="Monthly Production Planning",
        problem_class="LP",
        data_status="partial",
        sense="max",
        variables=variables,
        objective={"sense": "max", "coefficients": {}, "constant": 0.0},
        constraints=constraints,
        bounds=nonnegative_bounds(variables),
        integrality=continuous_integrality(),
        missing_data=[
            "monthly demand D_t",
            "monthly selling price P_t",
            "monthly raw material availability M_t",
            "monthly regular-time production cost c^R_t",
            "monthly overtime production cost c^O_t",
        ],
        notes=[
            "Inventory-flow, regular-capacity, overtime-capacity, and final-inventory constraints are included.",
            "Demand, material, and objective coefficients require monthly table data.",
        ],
        parameter_definitions={
            "initial_inventory": 50,
            "final_inventory_min": 50,
            "inventory_carrying_cost_per_ton_month": 1,
            "regular_capacity": regular_capacity,
            "overtime_capacity": overtime_capacity,
        },
        constraint_templates=["s_t <= D_t", "r_t + o_t <= M_t"],
    )

