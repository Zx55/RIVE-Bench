"""The reviewed source-only geometric inference and final judgment."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    packet_sha256="7198038780df974abda94724ec8770fdf50cb47cda054b6510bfd1ea2a6022b3",
    sources=(
        "The actual witness point and tag positions determine all ray crossings.",
        "The photographed near slats fix both independent opening intervals and positive travel direction.",
        "The far shutter gives its two intervals and opposite belt direction.",
        "The live belt and stop ruler fix the common final travel.",
    ),
    steps=(
        Step(
            "near",
            "I",
            ("v1", "v2"),
            "Project each witness-to-tag ray to the near shutter and derive its signed gap windows.",
        ),
        Step(
            "far",
            "I",
            ("v1", "v3"),
            "Derive the independent far shutter windows at its own ray depths.",
        ),
        Step(
            "phase",
            "J",
            ("near", "far", "v4"),
            "Intersect both shutters' windows and the common travel stop.",
        ),
        Step(
            "verdict",
            "Q",
            ("phase",),
            "Count exactly two disjoint visible windows of positive length.",
        ),
    ),
    query_level=4,
    interfaces=("near shutter", "far shutter", "common belt stop"),
    source_positions=(1, 2, 3, 4),
    judgment=FinalJudgment(
        kind="interior_events",
        shortcut="counting separate visible windows after synchronizing two moving slat banks",
        witness="Check both faces of each shutter. A gives two separate intervals. B and C each give one and D gives three. The alternative far shutter gives two only for D.",
    ),
)
