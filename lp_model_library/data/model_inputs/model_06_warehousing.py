from .common import constraint, continuous_integrality, make_model, nonnegative_bounds


def build_model():
    months = [1, 2, 3, 4, 5]
    requirements = {1: 30, 2: 20, 3: 40, 4: 10, 5: 50}
    lease_cost = {1: 650, 2: 1000, 3: 1350, 4: 1600, 5: 1900}
    starts_and_terms = [(s, t) for s in months for t in range(1, 6 - s + 1)]
    variables = [f"x_{s}_{t}" for s, t in starts_and_terms]

    constraints = []
    for month in months:
        coefficients = {
            f"x_{s}_{t}": 1
            for s, t in starts_and_terms
            if s <= month and s + t - 1 >= month
        }
        constraints.append(
            constraint(f"month_{month}_space_requirement", coefficients, ">=", requirements[month])
        )

    return make_model(
        model_id=6,
        name="Warehousing",
        problem_class="LP",
        data_status="complete",
        sense="min",
        variables=variables,
        objective={
            "sense": "min",
            "coefficients": {f"x_{s}_{t}": lease_cost[t] for s, t in starts_and_terms},
            "constant": 0.0,
        },
        constraints=constraints,
        bounds=nonnegative_bounds(variables),
        integrality=continuous_integrality(),
        notes=["Space variables are measured in thousand square feet."],
    )

