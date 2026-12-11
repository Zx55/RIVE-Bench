from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "Entire uniform tub outline and bottom, with fixed rib and axle mounting locations.",
        "Fitted wedge orientation and seat direction, identified by the same forward rib and latch.",
        "Near–far longitudinal support distances from the common keyed rail.",
    ),
    steps=(
        Step(
            "grade",
            "B1",
            ("v1", "v2"),
            "Transfer the installed lip grade from free plumb into cart axes.",
        ),
        Step(
            "body",
            "B1",
            ("v1", "v3"),
            "Locate tub center relative to each axle choice.",
        ),
        Step(
            "project",
            "J",
            ("grade", "body"),
            "Intersect the gravity line with the support plane.",
        ),
        Step(
            "stable",
            "Q",
            ("project",),
            "Keep the base with both longitudinal reactions compressive.",
        ),
    ),
    query_level=2,
    source_positions=(1, 2, 4),
    judgment=FinalJudgment(
        "feasibility",
        "A level-deck shortcut chooses C. The installed rising lip gives B, while a plausible descending lip gives D. Keep only the installed wedge in the measured grade view.",
        "default key B, alternate D",
    ),
    packet_sha256="db57a937f19b2f1e26a3f0138886673b290a8f96bbd0997610cc7d567f18a0c2",
)
