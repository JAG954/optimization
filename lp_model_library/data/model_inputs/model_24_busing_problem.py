from .common import (
    make_model,
    nonnegative_bounds,
    optional_integer_integrality,
)


def build_model():
    areas = [1, 2, 3, 4, 5]
    schools = ["B", "W", "P"]
    variables = [f"x_{i}_{j}" for i in areas for j in schools]
    return make_model(
        model_id=24,
        name="Busing Problem",
        problem_class="LP",
        data_status="partial",
        sense="min",
        variables=variables,
        objective={"sense": "min", "coefficients": {}, "constant": 0.0},
        constraints=[],
        bounds=nonnegative_bounds(variables),
        integrality=optional_integer_integrality(
            variables,
            "Default formulation is LP relaxation; enforce integer assignments only if individual students must be indivisible.",
        ),
        missing_data=[
            "area student counts N_i",
            "area minority fractions m_i",
            "school capacities K_j",
            "area-school distances d_ij",
        ],
        notes=["Variable structure is included; assignment, capacity, minority-fraction, and distance constraints require missing data."],
        parameter_definitions={"minority_fraction_bounds": {"lb": 0.30, "ub": 0.75}, "max_distance": 2.6},
        constraint_templates=[
            "sum_j x_i_j = N_i for each area i",
            "sum_i x_i_j <= K_j for each school j",
            "sum_i m_i x_i_j <= 0.75 sum_i x_i_j for each school j",
            "sum_i m_i x_i_j >= 0.30 sum_i x_i_j for each school j",
            "x_i_j = 0 when d_i_j > 2.6",
        ],
    )

