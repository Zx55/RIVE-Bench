"""Shortest supported source-only geometry."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    packet_sha256="0857591ff421484b03f0ef2bc1dfd2578a57fb9f72ac87a6afaf3478025a1f40",
    sources=(
        "The launch axis is fixed by a physical direction jig and zero pin.",
        "Both installed glass faces are measured along the same x axis.",
        "The detector plane and each strip's two boundaries are identified separately.",
    ),
    steps=(
        Step(
            "glass",
            "I",
            ("v1",),
            "Recover the incident ratio and apply Snell's law at the entry.",
        ),
        Step(
            "offset",
            "I",
            ("glass", "v2"),
            "Use the plate thickness to accumulate the in-glass offset and restore the original angle at exit.",
        ),
        Step(
            "verdict",
            "Q",
            ("offset", "v3"),
            "Trace the exit ray to the detector and compare its intercept with the strip bounds.",
        ),
    ),
    query_level=4,
    judgment=FinalJudgment("feasibility", shortcut="", witness=""),
    interfaces=("glass entry face", "glass exit face"),
    source_positions=(1, 2, 3),
)
