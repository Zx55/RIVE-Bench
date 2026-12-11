"""Minimal evidence dependency for the released packet."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "Silver strip and marked eye at the viewing height",
        "Longitudinal extent of the four labels",
        "Recess depths matched to the label identities",
    ),
    steps=(
        Step(
            "label",
            "J",
            ("v2", "v3"),
            "Read actual depth and both lateral endpoints of each same-letter label.",
        ),
        Step(
            "rays",
            "J",
            ("label", "v1"),
            "Unfold the eye-to-label-edge rays at their different actual depths.",
        ),
        Step(
            "verdict",
            "Q",
            ("rays", "v1"),
            "Require the resulting segment within the horizontal span of the silver face.",
        ),
    ),
    query_level=4,
    interfaces=("silver face", "label depth rail"),
    packet_sha256="e907100503e85949f81215cb8296861a8465a12eee1e8476511d0f7ad227d63f",
    source_positions=(2, 3, 4),
    judgment=FinalJudgment(
        "feasibility",
        shortcut="Treat all labels as having the eye's depth",
        witness="Treat all labels as having the eye's depth: AD; Accept a partially visible label: ABCD",
    ),
)
