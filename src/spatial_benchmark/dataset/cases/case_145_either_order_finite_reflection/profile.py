"""Minimal evidence dependency for the released packet."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "Label plane / XY landmark",
        "Four eye locations in common plan units",
        "Vertical installed mirror at X=8",
        "Horizontal installed mirror at Y=8",
    ),
    steps=(
        Step(
            "plates",
            "J",
            ("v3", "v4"),
            "Register both inward reflecting planes and their separate extents.",
        ),
        Step(
            "image",
            "I",
            ("v1", "plates"),
            "Reflect the target in both perpendicular lines to create a single virtual target.",
        ),
        Step(
            "hits",
            "J",
            ("v2", "image", "plates"),
            "Order the intersections for each station according to the actual sight ray.",
        ),
        Step("fold", "I", ("hits",), "Fold the later hit to the original plan."),
        Step(
            "verdict",
            "Q",
            ("fold", "plates"),
            "Require each bounce to be inside its finite mirror span.",
        ),
    ),
    query_level=4,
    interfaces=("first finite silver surface", "second finite silver surface"),
    packet_sha256="60d68f04635ecaacbb5491d5afd941c6113d41dcca869b14a33f3079d482dab4",
    source_positions=(1, 2, 3, 4),
    judgment=FinalJudgment(
        "feasibility",
        shortcut="Check the horizontal face alone",
        witness="Check the horizontal face alone: ABC; Check the vertical face alone: BCD; Assume a fixed first bounce: C",
    ),
)
