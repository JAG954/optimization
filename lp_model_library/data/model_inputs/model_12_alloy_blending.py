from .common import constraint, continuous_integrality, make_model, nonnegative_bounds


def build_model():
    alloys = [1, 2, 3, 4, 5]
    costs = {1: 19, 2: 17, 3: 23, 4: 21, 5: 25}
    tin = {1: 0.60, 2: 0.25, 3: 0.45, 4: 0.20, 5: 0.50}
    zinc = {1: 0.10, 2: 0.15, 3: 0.45, 4: 0.50, 5: 0.40}
    lead = {1: 0.30, 2: 0.60, 3: 0.10, 4: 0.30, 5: 0.10}
    variables = [f"x_{i}" for i in alloys]
    constraints = [
        constraint("fraction_sum", {f"x_{i}": 1 for i in alloys}, "=", 1),
        constraint("tin_fraction", {f"x_{i}": tin[i] for i in alloys}, "=", 0.40),
        constraint("zinc_fraction", {f"x_{i}": zinc[i] for i in alloys}, "=", 0.35),
        constraint("lead_fraction", {f"x_{i}": lead[i] for i in alloys}, "=", 0.25),
    ]
    return make_model(
        model_id=12,
        name="Alloy Blending",
        problem_class="LP",
        data_status="complete",
        sense="min",
        variables=variables,
        objective={
            "sense": "min",
            "coefficients": {f"x_{i}": costs[i] for i in alloys},
            "constant": 0.0,
        },
        constraints=constraints,
        bounds=nonnegative_bounds(variables),
        integrality=continuous_integrality(),
        notes=[],
    )

