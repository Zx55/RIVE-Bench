"""Describe the recovered drive and minimum-distance judgment."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    packet_sha256="14c4fd340851add570d92720f474625feab1bc81885ceac1a3f82d6c4b1105c7",
    sources=(
        "The keyed follower grips one live run of the working belt.",
        "The A and B layout shows each pair's start offsets in the rail frame.",
        "The C and D layout shows the rest of the start offsets in the same frame.",
        "The master end stop and marked head rims give travel and the two radii.",
    ),
    steps=(
        Step(
            "signed_drive",
            "B1",
            ("v1",),
            "Recover the follower movement sense from the physical coupling.",
        ),
        Step(
            "positions",
            "I",
            ("v2", "v3"),
            "Locate the starting displacements and perpendicular rails.",
        ),
        Step(
            "phase",
            "J",
            ("signed_drive", "positions", "v4"),
            "Fix both moving positions in a shared stroke parameter.",
        ),
        Step(
            "answer",
            "Q",
            ("phase",),
            "Minimize squared center distance over the bounded drive phase and compare to the two radii.",
        ),
    ),
    query_level=4,
    judgment=FinalJudgment(
        kind="interior_events",
        shortcut="Check separation only at the two master end stops.",
        witness="A starts and finishes separated, but its interior minimum distance is below the combined radii. B and C remain apart despite intersecting rail lines.",
    ),
    interfaces=("master to follower drive", "head footprint to cross rail"),
    source_positions=(2, 3, 4, 5),
)
