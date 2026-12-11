"""Track the fixed return inference and continuous contact query."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    packet_sha256="9743eaf1163edd15a80996542e9e7e701da304cf1316404625013ffbe63bc4dd",
    sources=(
        "The cutaway exposes a fixed-length guide return around the corner and a separate spring reel.",
        "The mounted sliders show both start positions and the brass travel stop.",
        "The registered witness board gives the four dot centers.",
    ),
    steps=(
        Step(
            "return",
            "B1",
            ("v1",),
            "Separate the fixed drive return from the length-varying exposed cord.",
        ),
        Step(
            "travel",
            "I",
            ("return", "v2"),
            "Recover the invariant sum of guide coordinates and the bounded phase.",
        ),
        Step(
            "answer",
            "Q",
            ("travel", "v3"),
            "Test whether the cord-side polynomial reaches zero anywhere in the allowed interval.",
        ),
    ),
    query_level=4,
    judgment=FinalJudgment(
        kind="interior_events",
        shortcut="Check the two endpoint cords or assume the entire triangular rail enclosure is swept.",
        witness="A is missed by both stop cords but reached twice inside the travel interval. B, C and D sit inside the bounding triangle yet miss the actual finite motion.",
    ),
    interfaces=("fixed return to sliders", "witness board to indexed corner"),
    source_positions=(2, 3, 4),
)
