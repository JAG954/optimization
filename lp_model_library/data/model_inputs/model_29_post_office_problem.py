from .common import (
    make_model,
    nonnegative_bounds,
    optional_integer_integrality,
)


def build_model():
    variables = ["x_1", "x_2", "x_3"] + [f"I_{t}" for t in range(1, 25)]
    return make_model(
        model_id=29,
        name="Post Office Problem",
        problem_class="LP",
        data_status="partial",
        sense="min",
        variables=variables,
        objective={
            "sense": "min",
            "coefficients": {"x_1": 31.20, "x_2": 28.80, "x_3": 30.40},
            "constant": 0.0,
        },
        constraints=[],
        bounds=nonnegative_bounds(variables),
        integrality=optional_integer_integrality(
            ["x_1", "x_2", "x_3"],
            "Default formulation is LP relaxation; enforce integer shift staffing only if whole employees are required.",
        ),
        missing_data=[
            "hourly cumulative arrivals A_t or hourly arrivals a_t",
            "shift active mapping s(t) for hours t=1,...,24",
        ],
        notes=[
            "Objective coefficients are included.",
            "Inventory-flow and no-idle-processing constraints require hourly arrivals and the active-shift map.",
        ],
        parameter_definitions={
            "pieces_processed_per_employee_hour": 1800,
            "initial_inventory": 0,
            "same_day_processing": True,
        },
        constraint_templates=[
            "I_t = I_t-1 + a_t - 1800 x_s(t) for t=1,...,24 with I_0=0",
            "I_t >= 0 for t=1,...,24",
            "I_24 = 0",
            "1800 x_s(t) <= I_t-1 + a_t for t=1,...,24",
        ],
    )
