"""Reviewed source-only derivation for perspective display strips."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    packet_sha256="fffa80c882ebecf92397263e0084de48423fc1512e037e0f2d8fe35d8f4092f4",
    sources=(
        "The camera has a visible forward axis and actual shifted or centered eyepoint.",
        "The first two strip pairs are surveyed with all four endpoints and their positive depth.",
        "The other two strip pairs use the same signed datum.",
    ),
    steps=(
        Step(
            "eye",
            "B1",
            ("v1",),
            "Determine the signed projection origin and heading from the keyed register.",
        ),
        Step(
            "bedab",
            "I",
            ("eye", "v2"),
            "Compute all red and turquoise endpoint bearings for the first two alternatives.",
        ),
        Step(
            "bedcd",
            "I",
            ("eye", "v3"),
            "Compute the corresponding endpoints for the other two alternatives.",
        ),
        Step(
            "verdict",
            "Q",
            ("bedab", "bedcd"),
            "Compare projected widths using the full perspective endpoint differences.",
        ),
    ),
    query_level=4,
    interfaces=(),
    judgment=FinalJudgment(kind="feasibility"),
    source_positions=(1, 2, 4),
)
