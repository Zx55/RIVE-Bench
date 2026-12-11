"""Shortest supported source-only geometry."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    packet_sha256="b7f78dbfec8b58be4194d9f34e9fb825939497da4fd0aa3edc7231f825a4fbc1",
    sources=(
        "The trial post and its shadow give the lamp height, and a separate gauge gives the screen height.",
        "The plan shows both working lamp feet and two finite screen ends in a common frame.",
        "The opposing corners of each labeled rectangular mat register to the same floor frame.",
    ),
    steps=(
        Step(
            "height",
            "I",
            ("v1",),
            "Recover the common lamp height from the post and its shadow.",
        ),
        Step(
            "shadows",
            "J",
            ("height", "v2"),
            "Transfer the height to both stations and project the screen's top and lateral ends onto the floor.",
        ),
        Step(
            "overlap",
            "I",
            ("shadows",),
            "Intersect the two nonnested footprints.",
        ),
        Step(
            "verdict",
            "Q",
            ("overlap", "v3"),
            "Require every corner of a mat to lie in that common shadow.",
        ),
    ),
    query_level=4,
    judgment=FinalJudgment(
        "feasibility",
        shortcut="Use only the plan overlap and ignore the screen top.",
        witness="Plan overlap gives BC; the finite screen height leaves only B.",
    ),
    interfaces=("calibration post and floor", "working screen", "mat plane"),
    source_positions=(1, 3, 4),
)
