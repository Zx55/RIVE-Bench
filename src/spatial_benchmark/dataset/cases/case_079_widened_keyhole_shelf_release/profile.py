"""Combine the measured left and right release intervals."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "The four named shelves' left installed through-slots, circular releases, and retained screws.",
        "The same four named shelves' right installed through-slots, circular releases, and retained screws.",
    ),
    steps=(
        Step(
            "pair",
            "B0",
            ("v1", "v2"),
            "Use the printed shelf names to pair mounting sides.",
        ),
        Step(
            "fit",
            "Q",
            ("pair",),
            "Pair the two plates for each named board and intersect their legal horizontal shift intervals before pulling forward.",
        ),
    ),
    query_level=2,
    source_positions=(1, 3),
    judgment=FinalJudgment("feasibility"),
    packet_sha256="9173de2f190d05c962a28c479ef190b8abe096f3fdf01970427e769819d3b012",
)
