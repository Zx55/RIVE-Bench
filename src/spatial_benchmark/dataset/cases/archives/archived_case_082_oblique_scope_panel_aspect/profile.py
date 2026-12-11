"""Reviewed source-only derivation for oblique scope panel aspect."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    packet_sha256="32a7fd1d36e8368339f26de8290962318f07f563d41ec47aaa242edc08266932",
    sources=(
        "Paired keyed pins define the horizontal scope direction.",
        "The four floor seams reveal each panel's signed base vector.",
        "The end-on height survey binds the panels to their complete vertical extents.",
    ),
    steps=(
        Step(
            "horizontal",
            "I",
            ("v1", "v2"),
            "Resolve the working scope's transverse direction and project each floor span.",
        ),
        Step(
            "height",
            "B0",
            ("v3",),
            "Read the visible height of the matching labeled panels.",
        ),
        Step(
            "verdict",
            "Q",
            ("horizontal", "height"),
            "Compare each projected width with its separately measured height.",
        ),
    ),
    query_level=4,
    interfaces=(),
    judgment=FinalJudgment(kind="feasibility"),
    source_positions=(2, 3, 4),
)
