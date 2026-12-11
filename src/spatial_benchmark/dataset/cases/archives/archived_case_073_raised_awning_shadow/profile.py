"""Shortest supported argument for the tilted raised receiver."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    packet_sha256="e77c175c599500d2190d3984675d8d0b02d5e95e96bcc5295991c7ddebd1950b",
    sources=(
        "The calibration post and its signed shadow set the parallel ray slope.",
        "Both floor-shadow endpoints lie in the same registered X section.",
        "The mounted display's pivot and strut determine its pitched surface.",
        "A plan survey shows both endpoints of each strip.",
    ),
    steps=(
        Step("slope", "I", ("v1",), "Find signed shadow displacement per unit rise."),
        Step(
            "surface",
            "I",
            ("v3",),
            "Recover height as a function of X from both supports.",
        ),
        Step(
            "projection",
            "J",
            ("slope", "surface", "v4"),
            "Back-project each strip endpoint separately to the correct floor datum.",
        ),
        Step(
            "verdict",
            "Q",
            ("projection", "v2"),
            "Require full shadow containment in all rows.",
        ),
    ),
    query_level=4,
    judgment=FinalJudgment(
        "feasibility",
        shortcut="Translate the whole footprint by the pivot height or test only strip centers.",
        witness="Either shortcut gives BCD; the tilted surface carries the far edge of C past the floor-shadow boundary.",
    ),
    interfaces=("signed light calibration", "floor shadow and mounted tilted receiver"),
    source_positions=(2, 3, 4, 5),
)
