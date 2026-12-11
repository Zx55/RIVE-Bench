"""Capture the signed cam action before judging complete flange extraction."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    Step,
)

PROFILE = DifficultyProfile(
    packet_sha256="6e3a9df87e5312497cd7804d8d004ec014d2f2991b46b257883e2bc2620ba6f2",
    sources=(
        "The first powered cam lines up with exactly one of two distinguishable roller guides.",
        "The indexed connecting rocker exposes the installed polarity of the selector.",
        "Two separately installed rear bars expose their travel when engaged.",
        "The intact cabinet shows each flange and the properly colored capture claws before reset.",
    ),
    steps=(
        Step(
            "which_cam",
            "B1",
            ("v1", "v2"),
            "Bind the front driven cam to the accessible follower, then follow its keyed rocker arm.",
        ),
        Step(
            "selector",
            "I",
            ("which_cam", "v3"),
            "Determine which rear rail engages using the visible installed rocker.",
        ),
        Step(
            "reset",
            "I",
            ("selector", "v3", "v4"),
            "Translate all the claws of the selected rail by its observed stroke while the other claws stay fixed.",
        ),
        Step(
            "query",
            "Q",
            ("reset", "v4"),
            "Check every full cover for interference at either flange.",
        ),
    ),
    query_level=3,
    interfaces=("front cam to rocker", "rocker to rear claw banks"),
    source_positions=(1, 2, 3, 4),
)
