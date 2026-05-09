from .common import constraint, continuous_integrality, make_model, nonnegative_bounds


def build_model():
    cargo_types = [1, 2, 3, 4]
    compartments = ["F", "C", "B"]
    availability = {1: 20, 2: 16, 3: 25, 4: 13}
    weight_capacity = {"F": 12, "C": 18, "B": 10}
    volume_capacity = {"F": 7000, "C": 9000, "B": 5000}
    volume_per_ton = {1: 500, 2: 700, 3: 600, 4: 400}
    profit = {1: 280, 2: 360, 3: 320, 4: 250}

    variables = [f"x_{i}_{j}" for i in cargo_types for j in compartments]
    constraints = []
    for i in cargo_types:
        constraints.append(
            constraint(
                f"cargo_{i}_availability",
                {f"x_{i}_{j}": 1 for j in compartments},
                "<=",
                availability[i],
            )
        )
    for j in compartments:
        constraints.append(
            constraint(
                f"compartment_{j}_weight_capacity",
                {f"x_{i}_{j}": 1 for i in cargo_types},
                "<=",
                weight_capacity[j],
            )
        )
        constraints.append(
            constraint(
                f"compartment_{j}_volume_capacity",
                {f"x_{i}_{j}": volume_per_ton[i] for i in cargo_types},
                "<=",
                volume_capacity[j],
            )
        )

    constraints.append(
        constraint(
            "balance_front_center",
            {
                **{f"x_{i}_F": 18 for i in cargo_types},
                **{f"x_{i}_C": -12 for i in cargo_types},
            },
            "=",
            0,
        )
    )
    constraints.append(
        constraint(
            "balance_center_back",
            {
                **{f"x_{i}_C": 10 for i in cargo_types},
                **{f"x_{i}_B": -18 for i in cargo_types},
            },
            "=",
            0,
        )
    )

    return make_model(
        model_id=11,
        name="Packing Problem",
        problem_class="LP",
        data_status="complete",
        sense="max",
        variables=variables,
        objective={
            "sense": "max",
            "coefficients": {f"x_{i}_{j}": profit[i] for i in cargo_types for j in compartments},
            "constant": 0.0,
        },
        constraints=constraints,
        bounds=nonnegative_bounds(variables),
        integrality=continuous_integrality(),
        notes=["Compartment balance requirements are encoded as linear equalities."],
    )

