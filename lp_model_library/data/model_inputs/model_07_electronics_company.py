from .common import (
    constraint,
    make_model,
    nonnegative_bounds,
    optional_integer_integrality,
)


def build_model():
    weeks = [1, 2, 3, 4]
    prices = {1: 20, 2: 18, 3: 16, 4: 14}
    variables = (
        [f"A_{t}" for t in weeks]
        + [f"I_{t}" for t in weeks]
        + [f"T_{t}" for t in weeks]
        + [f"H_{t}" for t in weeks]
        + [f"q_{t}" for t in weeks]
        + [f"N_{t}" for t in weeks]
    )

    constraints = [constraint("initial_trained_workers", {"N_1": 1}, "=", 40)]
    for t in weeks:
        constraints.append(
            constraint(
                f"trained_worker_balance_week_{t}",
                {f"A_{t}": 1, f"I_{t}": 1, f"H_{t}": 1, f"N_{t}": -1},
                "=",
                0,
            )
        )
        constraints.append(
            constraint(f"trainees_per_instructor_week_{t}", {f"T_{t}": 1, f"I_{t}": -3}, "=", 0)
        )
        constraints.append(
            constraint(f"radio_capacity_week_{t}", {f"q_{t}": 1, f"A_{t}": -50}, "<=", 0)
        )

    for t in [1, 2, 3]:
        constraints.append(
            constraint(
                f"trained_worker_transition_{t}_to_{t + 1}",
                {f"N_{t + 1}": 1, f"N_{t}": -1, f"T_{t}": -1},
                "=",
                0,
            )
        )

    constraints.append(
        constraint("total_order_cap", {f"q_{t}": 1 for t in weeks}, "<=", 21475)
    )

    coefficients = {}
    for t in weeks:
        coefficients[f"q_{t}"] = prices[t] - 5
        coefficients[f"A_{t}"] = -200
        coefficients[f"I_{t}"] = -200
        coefficients[f"H_{t}"] = -200
        coefficients[f"T_{t}"] = -100

    return make_model(
        model_id=7,
        name="Electronics Company",
        problem_class="LP",
        data_status="complete",
        sense="max",
        variables=variables,
        objective={"sense": "max", "coefficients": coefficients, "constant": 0.0},
        constraints=constraints,
        bounds=nonnegative_bounds(variables),
        integrality=optional_integer_integrality(
            variables,
            "Default formulation is LP relaxation; enforce integer workers and radios only if indivisibility is required.",
        ),
        notes=[],
    )

