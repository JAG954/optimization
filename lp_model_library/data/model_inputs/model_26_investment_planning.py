from .common import (
    apply_upper_bounds,
    constraint,
    continuous_integrality,
    make_model,
    nonnegative_bounds,
)


def build_model():
    periods = list(range(7))
    projects = [1, 2, 3]
    variables = (
        [f"x_{k}" for k in projects]
        + [f"B_{t}" for t in periods]
        + [f"L_{t}" for t in periods]
        + [f"S_{t}" for t in periods]
        + ["W"]
    )
    bounds = nonnegative_bounds(variables)
    bounds = apply_upper_bounds(bounds, {f"x_{k}": 1 for k in projects})
    bounds = apply_upper_bounds(bounds, {f"B_{t}": 2000000 for t in periods})
    constraints = [
        constraint("final_net_worth", {"W": 1, "S_6": -1, "B_6": 1.035}, "=", 0)
    ]
    return make_model(
        model_id=26,
        name="Investment Planning",
        problem_class="LP",
        data_status="partial",
        sense="max",
        variables=variables,
        objective={"sense": "max", "coefficients": {"W": 1}, "constant": 0.0},
        constraints=constraints,
        bounds=bounds,
        integrality=continuous_integrality(),
        missing_data=["project cash flows a_k,t for projects k=1,2,3 and periods t=0,...,6"],
        notes=["Known income values, rates, borrowing limits, project-fraction bounds, and final wealth equation are included."],
        parameter_definitions={
            "periods": periods,
            "exogenous_income": {
                0: 2000000,
                1: 500000,
                2: 400000,
                3: 380000,
                4: 360000,
                5: 340000,
                6: 300000,
            },
            "borrowing_rate_per_period": 0.035,
            "investment_rate_per_period": 0.03,
            "borrowing_principal_limit": 2000000,
        },
        constraint_templates=[
            "e_t + sum_k a_k_t x_k + B_t + 1.03 S_t-1 = S_t + L_t + 1.035 B_t-1 for t=0,...,6",
            "S_-1 = 0 and B_-1 = 0",
        ],
    )

