from .common import continuous_integrality, make_model, nonnegative_bounds


def build_model():
    sites = [1, 2, 3, 4]
    species = ["P", "S", "W", "H"]
    variables = [f"x_{i}_{j}" for i in sites for j in species]
    return make_model(
        model_id=13,
        name="Forestry Problem",
        problem_class="LP",
        data_status="partial",
        sense="max",
        variables=variables,
        objective={"sense": "max", "coefficients": {}, "constant": 0.0},
        constraints=[],
        bounds=nonnegative_bounds(variables),
        integrality=continuous_integrality(),
        missing_data=[
            "site acreages A_i",
            "expected yield coefficients y_ij",
            "revenue coefficients r_ij",
        ],
        notes=["Variable structure and yield targets are recorded; numeric tables are required before solving."],
        parameter_definitions={
            "sites": sites,
            "species": species,
            "minimum_expected_yields": {"P": 22.5, "S": 9, "W": 4.8, "H": 3.5},
        },
        constraint_templates=[
            "sum_j x_i_j <= A_i for each site i",
            "sum_i y_iP x_i_P >= 22.5",
            "sum_i y_iS x_i_S >= 9",
            "sum_i y_iW x_i_W >= 4.8",
            "sum_i y_iH x_i_H >= 3.5",
        ],
    )

