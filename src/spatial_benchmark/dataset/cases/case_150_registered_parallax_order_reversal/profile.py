"""Minimal evidence dependency for the released packet."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "Round marker / near rail at X=6",
        "Square marker / far rail at X=12",
        "Ordered camera stops on the local carriage rail",
        "Dowel registration / carriage zero and depth marks",
        "Fixed wall slot at X=3",
    ),
    steps=(
        Step(
            "targets",
            "J",
            ("v1", "v2"),
            "Associate independently mounted markers by test ID.",
        ),
        Step(
            "register",
            "J",
            ("v3", "v4"),
            "Transfer the ordered carriage positions into the target datum.",
        ),
        Step(
            "order",
            "J",
            ("targets", "register"),
            "Compare signed angular slopes at both positions using the two actual depths.",
        ),
        Step(
            "seen",
            "J",
            ("order", "targets", "register", "v5"),
            "Project both marker rays at both positions through the finite aperture.",
        ),
        Step(
            "verdict",
            "Q",
            ("seen",),
            "Check corrected order reversal with both markers visible.",
        ),
    ),
    query_level=4,
    interfaces=(
        "target rail pair",
        "camera carriage",
        "dowel register",
        "wall opening",
    ),
    packet_sha256="1b287c3e314c81b1267959f6c71d90cc1f7f8ff5d0faff31ff237d0f037f02a2",
    source_positions=(1, 2, 3, 5, 6),
    judgment=FinalJudgment(
        "feasibility",
        shortcut="Test the order reversal and skip visibility",
        witness="Test the order reversal and skip visibility: BC; Use the local rail scale as the world register: BC",
    ),
)
