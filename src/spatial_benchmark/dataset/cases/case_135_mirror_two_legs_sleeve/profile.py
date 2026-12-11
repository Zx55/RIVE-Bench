"""The reviewed source-only geometric inference and final judgment."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    packet_sha256="491c679c755498d99865b64b9c9d1b5426e3a4e218a9095bf88cdeac56e2d7b2",
    sources=(
        "The eye-chart locates all four eye centers and the brass label on the same floor datum.",
        "The silver trim and back mark the active mirror and its two ends.",
        "The installed sleeve gives the endpoints of the opaque screen across both ray legs.",
    ),
    steps=(
        Step(
            "virtual",
            "I",
            ("v1", "v2"),
            "Unfold the target and derive each station's mirror intersection.",
        ),
        Step(
            "legs",
            "J",
            ("virtual", "v3"),
            "Transfer both physical rays through the sleeve plane.",
        ),
        Step(
            "verdict",
            "Q",
            ("virtual", "legs"),
            "Require an on-face bounce and neither sleeve intersection.",
        ),
    ),
    query_level=4,
    interfaces=("finite silver face", "opaque sleeve"),
    source_positions=(2, 3, 4),
    judgment=FinalJudgment(kind="feasibility"),
)
