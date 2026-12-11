"""Minimal evidence dependency for the released packet."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "First sighting / eye rail at X=0 and guide at X=4",
        "Second sighting / matching guide datum",
        "Installed wall opening at X=6",
        "Station eye marks at X=0",
    ),
    steps=(
        Step(
            "tag",
            "J",
            ("v1", "v2"),
            "Intersect two independently constrained guide rays.",
        ),
        Step(
            "verdict",
            "Q",
            ("tag", "v3", "v4"),
            "Check whether each station ray to the recovered tag clears the marked wall opening.",
        ),
    ),
    query_level=4,
    interfaces=("first sighting guide", "second sighting guide", "wall opening"),
    packet_sha256="a21c2d79c93f2e6f2072f864386cb8e6ea3ca4b75248fab70cf133b2bb55d684",
    source_positions=(1, 2, 3, 5),
    judgment=FinalJudgment(
        "feasibility",
        shortcut="Pick the first ray's apparent default tag depth",
        witness="Pick the first ray's apparent default tag depth: BC",
    ),
)
