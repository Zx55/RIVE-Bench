"""Shortest supported source-only geometry."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    packet_sha256="26bead198b81fb2874d33b96ea07f765814da093a07b7626543336f11fd834d4",
    sources=(
        "The eyepiece position and tested projected plane are bound by the same local datum.",
        "Both ends of the actual silver face are visible on its signed diagonal register.",
        "The physical bar endpoints and depths are separately measured.",
    ),
    steps=(
        Step(
            "virtual",
            "I",
            ("v2", "v3"),
            "Reflect the measured bars in the installed diagonal plane.",
        ),
        Step(
            "verdict",
            "Q",
            ("virtual", "v1"),
            "Clip the virtual bars to the finite viewing cone and compare the surviving apparent spans to the calibrated gauge.",
        ),
    ),
    query_level=4,
    judgment=FinalJudgment("feasibility", shortcut="", witness=""),
    interfaces=("finite mirror",),
    source_positions=(1, 2, 3),
)
