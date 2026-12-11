"""Minimal evidence dependency for the released packet."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "Calibration lamp 1 at X=0, height 8 / distal shadow mark",
        "Calibration lamp 2 at X=12, height 6 / distal shadow mark",
        "Position and height of third test lamp",
        "Strip edges on the station floor",
    ),
    steps=(
        Step(
            "ray1",
            "I",
            ("v1",),
            "Infer a first viable line for the concealed post top.",
        ),
        Step(
            "ray2",
            "I",
            ("v2",),
            "Infer a second viable line from the other shadow tip.",
        ),
        Step(
            "post",
            "J",
            ("ray1", "ray2"),
            "Locate the post foot and top from the intersection.",
        ),
        Step(
            "shadow",
            "J",
            ("post", "v3"),
            "Project the test-lamp shadow of the inferred post.",
        ),
        Step(
            "verdict",
            "Q",
            ("shadow", "v4"),
            "Require the whole strip inside the shadow.",
        ),
    ),
    query_level=4,
    interfaces=(
        "first calibration trial",
        "second calibration trial",
        "test lamp",
        "target strip",
    ),
    packet_sha256="67d1326f0470e5f2602de49f0c88ab019c45cdd0000459e266cb421de1839160",
    source_positions=(1, 2, 4, 5),
    judgment=FinalJudgment(
        "feasibility",
        shortcut="Use just the first tip and an assumed two-unit post",
        witness="Use just the first tip and an assumed two-unit post: CD",
    ),
)
