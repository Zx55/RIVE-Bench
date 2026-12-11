"""Minimal evidence dependency for the released packet."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "Eye marks / X=0",
        "Screen cross section / installed at X=4",
        "Second screen / installed at X=8",
        "Marked background strip / X=12",
    ),
    steps=(
        Step("near", "J", ("v1", "v2"), "Project the near screen from each station."),
        Step(
            "far",
            "J",
            ("v1", "v3"),
            "Independently project the far screen at a different scale.",
        ),
        Step(
            "union",
            "J",
            ("near", "far"),
            "Recover the actual union of blocked positions, preserving its gaps.",
        ),
        Step(
            "verdict", "Q", ("union", "v4"), "Require the entire strip in that union."
        ),
    ),
    query_level=4,
    interfaces=("near screen", "far screen", "target strip"),
    packet_sha256="e0b7d6040725e445fce70d08117cc7eaf4b56a11d7ce35e4ee886947321a4fc6",
    source_positions=(2, 3, 4, 5),
    judgment=FinalJudgment(
        "feasibility",
        shortcut="Require one screen to cover the strip by itself",
        witness="Require one screen to cover the strip by itself: no candidates; Compare only the two outside boundaries: AB; Use one projection scale for both screens: A",
    ),
)
