"""Reviewed source-only derivation for lost-motion flag order."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    packet_sha256="24da4cc5ced6250d4bf5d32aad469fb2f6bef81f0d266ef01adc6e08d5145f33",
    sources=(
        "The installed common-pitch drive shows the red to direct rack ratio.",
        "The same calibrated strips mark all three trip gaps.",
        "The active slotted joint gives the red rack's lost motion.",
    ),
    steps=(
        Step(
            "ratio",
            "I",
            ("v1",),
            "Find the signed output rates in common handle travel.",
        ),
        Step(
            "trips",
            "J",
            ("ratio", "v2", "v3"),
            "Transfer the rates to the separate flag distances and include the red dead stroke.",
        ),
        Step(
            "verdict",
            "Q",
            ("trips",),
            "Decide which red trips are between the two shared rack flags.",
        ),
    ),
    query_level=4,
    interfaces=("shared gear pair", "flag contacts", "slotted take-up"),
    judgment=FinalJudgment(
        kind="interior_events",
        shortcut="Assume immediate red travel or equal output rates.",
        witness="Ignoring the slotted joint misses B. A slower equal-rate red instead misses all qualifying windows.",
    ),
    source_positions=(1, 3, 4),
)
