"""Proposed evidence profile for the calibrated focus and hood geometry."""

from spatial_benchmark.dataset.authoring.difficulty import DifficultyProfile, Step

PROFILE = DifficultyProfile(
    sources=(
        "Upper-focused first specimen pair and both physical focus reference patches.",
        "Lower-focused second specimen pair and the same two reference levels.",
        "Open hood section, locating tongue, seating datum and calibrated upper and lower gauges.",
        "Physical red socket next to one of two distinct well-frame datum marks.",
    ),
    steps=(
        Step(
            "height",
            "B1",
            ("v1", "v2"),
            "Bind each specimen to its level by the signed focus setting and shared checker patch contrast.",
        ),
        Step(
            "hand",
            "B1",
            ("v1", "v2", "v3", "v4"),
            "Register the roof step in the signed well frame from the red socket and brass/steel datums.",
        ),
        Step(
            "ceilings",
            "I",
            ("v3",),
            "Compare the two finite underside heights with both focal reference planes.",
        ),
        Step(
            "clear",
            "Q",
            ("height", "hand", "ceilings", "v1", "v2"),
            "Check whether each complete specimen disc avoids the hood's occupied underside at its observed depth.",
        ),
    ),
    query_level=2,
    packet_sha256="dda8510c41dac8fdc3052d86a563356445d65d074161cf0a5d1cae33177225f7",
    source_positions=(1, 2, 3, 4),
)
