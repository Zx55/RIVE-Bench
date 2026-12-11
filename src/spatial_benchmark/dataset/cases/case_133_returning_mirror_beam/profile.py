"""Shortest supported source-only geometry."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    packet_sha256="34960a7b0cb41eb72e0a15b4d4ead0cc233407c8243e08a58dfc30dcfa632298",
    sources=(
        "The point emitter and detector plane are indexed on a common floor datum.",
        "The finite silver face is shown from its working side and both ends are marked.",
        "The opaque insert has a registered depth and two edges.",
        "The receiver strip extents share the reflected transverse frame.",
    ),
    steps=(
        Step(
            "virtual",
            "J",
            ("v1", "v2"),
            "Reflect the point source in the registered finite silver plane.",
        ),
        Step(
            "bounce",
            "I",
            ("virtual",),
            "Find which receiver coordinates have a bounce within the silver face.",
        ),
        Step(
            "blocked",
            "J",
            ("bounce", "v3"),
            "Propagate the two physical ray legs to the shared screen and remove both blocked intervals.",
        ),
        Step(
            "verdict",
            "Q",
            ("blocked", "v4"),
            "Require full-length coverage for one individually mounted strip.",
        ),
    ),
    query_level=4,
    judgment=FinalJudgment("feasibility", shortcut="", witness=""),
    interfaces=("working mirror", "opaque screen", "receiver"),
    source_positions=(1, 2, 3, 5),
)
