"""Structural profile for the reviewed five-view resin billet release."""

from spatial_benchmark.dataset.authoring.difficulty import (
    AliasWitness,
    DifficultyProfile,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "Round-keyed ruler and four ports give two color transition heights.",
        "Square-keyed ruler and four ports give two other color transition heights.",
        "Diamond-keyed ruler and four ports give both heights off the line of the first pair.",
        "Brass pointed collar and common datum ruler set the cut elevation.",
        "Overhead plate binds all three shape keys to plan positions and locates A–D.",
    ),
    steps=(
        Step(
            "plan_registration",
            "B2",
            ("v1", "v2", "v3", "v5"),
            "Place the three height columns in the ruler-and-template plan coordinate system.",
            AliasWitness(
                "The square jacket and square cover can align under opposite orientations.",
                "A half-turn gives A, B, D instead of B, D in the same nominal resin geometry.",
                "The brass round, square and diamond shapes register each vertical port row to one plan edge.",
            ),
        ),
        Step(
            "lower_interface",
            "J",
            ("plan_registration", "v1", "v2", "v3"),
            "Constrain one affine plane from the three clay-to-blue color brackets.",
        ),
        Step(
            "upper_interface",
            "J",
            ("plan_registration", "v1", "v2", "v3"),
            "Constrain a second affine plane from the three blue-to-ivory color brackets.",
        ),
        Step(
            "blue_section",
            "J",
            ("lower_interface", "upper_interface", "v4"),
            "Intersect the two lower and upper material constraints at the common cut height.",
        ),
        Step(
            "short_edges",
            "Q",
            ("blue_section", "v5"),
            "Decide whether the resulting convex blue section reaches both shorter edges within each rectangle.",
        ),
    ),
    query_level=2,
    review_notes=(
        "The marker registration and cut datum are internal to one fixture.",
    ),
    source_positions=(1, 2, 3, 4, 5),
    packet_sha256="163dc6fef0dc0823a5b8e4dd225cf09e727d7ce35dee06836e616452027e2602",
)
