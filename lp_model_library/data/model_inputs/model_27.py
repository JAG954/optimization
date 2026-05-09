from .common import constraint, continuous_integrality, make_model, nonnegative_bounds


MODEL_27_SERIES = [
    {"period": 1, "p": 3.8, "R": 0.05},
    {"period": 2, "p": 4.4, "R": 0.35},
    {"period": 3, "p": 5.7, "R": 1.0},
    {"period": 4, "p": 5.2, "R": 2.1},
    {"period": 5, "p": 7.7, "R": 3.7},
    {"period": 6, "p": 6.0, "R": 4.2},
    {"period": 7, "p": 5.4, "R": 4.3},
    {"period": 8, "p": 5.7, "R": 4.4},
    {"period": 9, "p": 5.5, "R": 4.3},
    {"period": 10, "p": 2.5, "R": 4.2},
    {"period": 11, "p": 0.8, "R": 3.6},
    {"period": 12, "p": 0.4, "R": 2.7},
]

P_VALUES = {row["period"]: row["p"] for row in MODEL_27_SERIES}
R_VALUES = {row["period"]: row["R"] for row in MODEL_27_SERIES}

MODEL_27_OBSERVATIONS = [
    {
        "i": i,
        "p_i": P_VALUES[i],
        "p_i_minus_1": P_VALUES[i - 1],
        "p_i_minus_2": P_VALUES[i - 2],
        "R_i": R_VALUES[i],
    }
    for i in range(3, 13)
]


def _coefficient_constraints():
    return [
        constraint("coefficient_sum", {"b_0": 1, "b_1": 1, "b_2": 1}, "=", 1),
        constraint("monotone_b0_b1", {"b_0": 1, "b_1": -1}, ">=", 0),
        constraint("monotone_b1_b2", {"b_1": 1, "b_2": -1}, ">=", 0),
    ]


def build_model_27a():
    observation_periods = [row["i"] for row in MODEL_27_OBSERVATIONS]
    variables = (
        ["b_0", "b_1", "b_2"]
        + [f"eplus_{i}" for i in observation_periods]
        + [f"eminus_{i}" for i in observation_periods]
    )
    constraints = []
    for row in MODEL_27_OBSERVATIONS:
        i = row["i"]
        constraints.append(
            constraint(
                f"residual_balance_{i}",
                {
                    "b_0": row["p_i"],
                    "b_1": row["p_i_minus_1"],
                    "b_2": row["p_i_minus_2"],
                    f"eplus_{i}": 1,
                    f"eminus_{i}": -1,
                },
                "=",
                row["R_i"],
            )
        )
    constraints.extend(_coefficient_constraints())
    return make_model(
        model_id="27a",
        name="Model 27(a) L1 Absolute Deviation",
        problem_class="LP",
        data_status="complete",
        sense="min",
        variables=variables,
        objective={
            "sense": "min",
            "coefficients": {
                **{f"eplus_{i}": 1 for i in observation_periods},
                **{f"eminus_{i}": 1 for i in observation_periods},
            },
            "constant": 0.0,
        },
        constraints=constraints,
        bounds=nonnegative_bounds(variables),
        integrality=continuous_integrality(),
        notes=["Residual equations use predicted output plus signed deviation variables equal to observed output."],
        source_data=MODEL_27_OBSERVATIONS,
        benchmark_results={
            "objective": 18.333333333333,
            "b_0": 1 / 3,
            "b_1": 1 / 3,
            "b_2": 1 / 3,
            "note": "Known result recorded as metadata only; build_model does not solve the LP.",
        },
    )


def build_model_27b():
    observation_periods = [row["i"] for row in MODEL_27_OBSERVATIONS]
    variables = ["b_0", "b_1", "b_2", "z"]
    constraints = []
    for row in MODEL_27_OBSERVATIONS:
        i = row["i"]
        constraints.append(
            constraint(
                f"positive_deviation_bound_{i}",
                {
                    "b_0": -row["p_i"],
                    "b_1": -row["p_i_minus_1"],
                    "b_2": -row["p_i_minus_2"],
                    "z": -1,
                },
                "<=",
                -row["R_i"],
            )
        )
        constraints.append(
            constraint(
                f"negative_deviation_bound_{i}",
                {
                    "b_0": row["p_i"],
                    "b_1": row["p_i_minus_1"],
                    "b_2": row["p_i_minus_2"],
                    "z": -1,
                },
                "<=",
                row["R_i"],
            )
        )
    constraints.extend(_coefficient_constraints())
    return make_model(
        model_id="27b",
        name="Model 27(b) L-infinity Maximum Absolute Deviation",
        problem_class="LP",
        data_status="complete",
        sense="min",
        variables=variables,
        objective={"sense": "min", "coefficients": {"z": 1}, "constant": 0.0},
        constraints=constraints,
        bounds=nonnegative_bounds(variables),
        integrality=continuous_integrality(),
        notes=["Two linear inequalities bound each absolute residual by z."],
        source_data=MODEL_27_OBSERVATIONS,
        benchmark_results={
            "objective": 3.633333333333,
            "b_0": 1 / 3,
            "b_1": 1 / 3,
            "b_2": 1 / 3,
            "note": "Known result recorded as metadata only; build_model does not solve the LP.",
        },
    )


def build_model():
    return make_model(
        model_id=27,
        name="Model 27",
        problem_class="LP",
        data_status="complete",
        sense=None,
        variables=[],
        objective={"sense": None, "coefficients": {}, "constant": 0.0},
        constraints=[],
        bounds={},
        integrality=continuous_integrality(),
        notes=[
            "This model has two LP variants: L1 absolute deviation and L-infinity maximum absolute deviation.",
            "Model 27 data is initialized directly in this model input module.",
            "No external CSV is required for Model 27.",
        ],
        variants={
            "model_27a_l1_absolute_deviation": build_model_27a(),
            "model_27b_linf_max_absolute_deviation": build_model_27b(),
        },
    )
