from .common import continuous_integrality, constraint, make_model, nonnegative_bounds


def build_model():
    operators = [1, 2, 3, 4, 5, 6]
    days = ["M", "T", "W", "R", "F"]
    variables = [f"x_{i}_{j}" for i in operators for j in days]
    constraints = [
        constraint(f"day_{day}_coverage", {f"x_{i}_{day}": 1 for i in operators}, "=", 14)
        for day in days
    ]
    return make_model(
        model_id=19,
        name="Personnel Scheduling",
        problem_class="LP",
        data_status="partial",
        sense="min",
        variables=variables,
        objective={"sense": "min", "coefficients": {}, "constant": 0.0},
        constraints=constraints,
        bounds=nonnegative_bounds(variables),
        integrality=continuous_integrality(),
        missing_data=[
            "operator hourly wage rates w_i",
            "operator-day availability matrix a_ij",
            "operator sex classification for weekly minimum-hour rules",
        ],
        notes=["Daily 14-hour coverage constraints are included; wage, availability, and weekly-minimum data are required before solving."],
        parameter_definitions={"operators": operators, "days": days, "daily_required_hours": 14},
        constraint_templates=[
            "0 <= x_i_j <= a_i_j for each operator i and day j",
            "sum_j x_i_j >= 8 for each male operator i",
            "sum_j x_i_j >= 7 for each female operator i",
        ],
    )

