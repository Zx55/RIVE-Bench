"""Source dependencies for the existing structural profile."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "The installed arm reach and its positive angular sense.",
        "Amber and blue vane placements for setups A and B.",
        "Amber and blue vane placements for setups C and D.",
    ),
    steps=(
        Step(
            "state",
            "I",
            ("v1",),
            "The installed arm reach and its positive angular sense.",
        ),
        Step(
            "join",
            "J",
            ("state", "v2", "v3"),
            "Register the applicable fixture to the other source observations.",
        ),
        Step(
            "verdict",
            "Q",
            ("join",),
            "Ignoring the finite radius makes a nominal early angular alignment incorrectly count as contact.",
        ),
    ),
    query_level=4,
    interfaces=(
        "Physical observation 1",
        "Physical observation 2",
        "Physical observation 3",
    ),
    packet_sha256="de652e241a5bebb8cdfdac72cd00f2b9b8adad8b420dd0b473c11a036f2f3d3c",
    source_positions=(1, 2, 4),
    judgment=FinalJudgment(
        kind="interior_events",
        shortcut="Ignoring the finite radius makes a nominal early angular alignment incorrectly count as contact.",
        witness="Base B and alternative D.",
        query_steps=(),
    ),
)
