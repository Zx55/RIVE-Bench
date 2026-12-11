"""Evidence profile for the frozen gallery gantry originals."""

from spatial_benchmark.dataset.authoring.difficulty import (
    AliasWitness,
    DifficultyProfile,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "First positions of the striped head and the diamond and round carriage badges.",
        "Second positions of the same head and carriage badges.",
        "Final carriage positions and the fixed stud plates above the hidden head.",
        "Plan chart with the fixed studs, perpendicular roof stripe, sockets, and lead length.",
    ),
    steps=(
        Step(
            "rigid_carriage",
            "B2",
            ("v1", "v2"),
            "Identify the carriage whose signed head offset remains constant across phases.",
            alias=AliasWitness(
                alternative="The single-phase offset is attached to the round carriage.",
                effect="The two feasible single-phase completions reach A or B instead of C.",
                decisive_cue="Only the diamond offset agrees in both head photographs.",
            ),
        ),
        Step(
            "final_carriage",
            "B0",
            ("rigid_carriage", "v3"),
            "Locate the selected diamond badge at its final stop.",
        ),
        Step(
            "hidden_connector",
            "I",
            ("rigid_carriage", "final_carriage"),
            "Translate the measured fixed offset with the stopped carriage.",
        ),
        Step(
            "plan_chart",
            "B0",
            ("hidden_connector", "v3", "v4"),
            "Use the fixed stud plates and roof stripe to place the connector in plan.",
        ),
        Step(
            "reach",
            "Q",
            ("plan_chart", "v4"),
            "Compare straight equal-height socket distances with the measured lead length.",
        ),
    ),
    query_level=1,
    packet_sha256="d04ba433a9db6e0897558465b7302d9b4ebaebdc8cf66d3eba1921601cca10b9",
)
