"""Reviewed source-only derivation for two release windows."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    packet_sha256="bb856811aa49059f6fdbfa72575ff4466a3449109884fa1acffc7f0efb5d6282",
    sources=(
        "The fitted cam has one rise and one fall around the peaked track.",
        "Candidate collars give permitted height and the masking shield's travel window on common ticks.",
        "The keyed input rail supplies the actual terminal phase.",
    ),
    steps=(
        Step(
            "cam",
            "I",
            ("v1", "v2"),
            "Find both travel intervals of the inclined cam in each collar's lift range.",
        ),
        Step(
            "masked",
            "J",
            ("cam", "v2", "v3"),
            "Intersect those intervals with the shield traveling limits and keyed hard stop.",
        ),
        Step(
            "verdict",
            "Q",
            ("masked",),
            "Require two disconnected releases of positive length.",
        ),
    ),
    query_level=4,
    interfaces=("cam track", "release collar", "shield stop"),
    judgment=FinalJudgment(
        kind="interior_events",
        shortcut="Count rising and falling as separate regardless of continuity or accept any overlap.",
        witness="B remains free through the cam peak so its apparent two ramp portions form one interval. C can pass on just one side of the peak.",
    ),
    source_positions=(1, 2, 4),
)
