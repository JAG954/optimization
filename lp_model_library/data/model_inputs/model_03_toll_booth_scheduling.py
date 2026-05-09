from .common import (
    constraint,
    make_model,
    nonnegative_bounds,
    optional_integer_integrality,
)

WORK_OFFSETS = (0, 1, 2, 3, 5, 6, 7, 8)


def works_during_hour(start_hour, hour):
    return int((hour - start_hour) % 24 in WORK_OFFSETS)


def coverage_matrix():
    return [
        [works_during_hour(start_hour, hour) for start_hour in range(24)]
        for hour in range(24)
    ]


def build_model(demand=None):
    variables = [f"x_{h}" for h in range(24)]
    matrix = coverage_matrix()
    constraints = []
    missing_data = ["hourly staffing requirements d_t for t=0,...,23"]
    data_status = "partial"
    demand_values = [None] * 24

    if demand is not None:
        if len(demand) != 24:
            raise ValueError("demand must contain exactly 24 hourly values")
        demand_values = list(demand)
        missing_data = []
        data_status = "complete"
        for hour, row in enumerate(matrix):
            constraints.append(
                constraint(
                    f"hour_{hour}_coverage",
                    {f"x_{h}": row[h] for h in range(24) if row[h]},
                    ">=",
                    demand_values[hour],
                )
            )

    return make_model(
        model_id=3,
        name="Toll Booth Scheduling",
        problem_class="LP",
        data_status=data_status,
        sense="min",
        variables=variables,
        objective={
            "sense": "min",
            "coefficients": {variable: 1 for variable in variables},
            "constant": 0.0,
        },
        constraints=constraints,
        bounds=nonnegative_bounds(variables),
        integrality=optional_integer_integrality(
            variables,
            "Default formulation is LP relaxation; enforce integer variables only if whole collectors are required.",
        ),
        missing_data=missing_data,
        notes=[
            "A collector starting at hour h works offsets 0,1,2,3,5,6,7,8 modulo 24.",
            "Pass a 24-entry demand vector to build_model(demand=...) to create runnable coverage constraints.",
        ],
        parameters={
            "demand": demand_values,
            "work_pattern_offsets": list(WORK_OFFSETS),
            "coverage_matrix": matrix,
        },
    )

