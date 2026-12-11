"""Source dependencies for the existing structural profile."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "The fitted guide's lateral lane and the receiving latch lanes.",
        "Rising fork ramps and finite bay posts in section.",
        "The height of the one-way trigger above the level rail.",
    ),
    steps=(
        Step(
            "state",
            "I",
            ("v1",),
            "The fitted guide's lateral lane and the receiving latch lanes.",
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
            "The fork can finish high enough while striking too early or too late, even when its final path passes the bay.",
        ),
    ),
    query_level=4,
    interfaces=(
        "Physical observation 1",
        "Physical observation 2",
        "Physical observation 3",
    ),
    packet_sha256="b34b16df4da2184fb51e6914bb44d0095ddacd5ba6f26661b43c1d038bb4ef61",
    source_positions=(2, 3, 4),
    judgment=FinalJudgment(
        kind="interior_events",
        shortcut="The fork can finish high enough while striking too early or too late, even when its final path passes the bay.",
        witness="Base C and alternative A.",
        query_steps=(),
    ),
)
