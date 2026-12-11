"""Shortest reviewed inference from the sufficient originals."""

from spatial_benchmark.dataset.authoring.difficulty import (
    AliasWitness,
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    packet_sha256="73c6279b7b27e0de4f08630617b6c57175b0b03ab519ce7075b0696ede6c18ff",
    sources=(
        "The lowered board and common head fix the baseline supply and exclude the high sill.",
        "The accessible return face shows which keyed collar engages the sleeve.",
        "The low side exposes the independent runs at the apparent crossing.",
    ),
    steps=(
        Step(
            "return",
            "B2",
            ("v1", "v2"),
            "Bind the seated sleeve to the actual return outlet.",
            alias=AliasWitness(
                "The spare socket could take the seated sleeve.",
                "A receives water instead of B.",
                "The blue sleeve spans the actual right outlet collars.",
            ),
        ),
        Step(
            "overpass",
            "B2",
            ("v1", "v3"),
            "Separate the elevated chute from the lower branch.",
            alias=AliasWitness(
                "A tee could join the visible crossing.",
                "A receives water in addition to the two actual beds.",
                "The raking side view reveals a gap between the two supports at their crossing.",
            ),
        ),
        Step(
            "fed",
            "J",
            ("return", "overpass"),
            "Trace the remaining gravity-fed connections after the spillboard shuts.",
        ),
        Step(
            "answer",
            "Q",
            ("fed",),
            "Test each candidate under the stated geometric rule.",
        ),
    ),
    query_level=2,
    interfaces=("header and downstream beds", "return selector", "crossing elevations"),
    judgment=FinalJudgment("feasibility"),
    source_positions=(2, 3, 4),
)
