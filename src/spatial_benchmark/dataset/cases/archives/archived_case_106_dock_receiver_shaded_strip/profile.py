"""Shortest reviewed inference from the sufficient originals."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "The hoods and receiving strip stops identify the shaded regions and the actual working endpoints.",
        "The calibrated receiver view identifies the edge positions and strip lengths on the same scale.",
    ),
    steps=(
        Step(
            "working",
            "B1",
            ("v1", "v2"),
            "Match the lettered setups with the measurement scan and identify the physical working endpoints.",
        ),
        Step(
            "clip",
            "I",
            ("working",),
            "Intersect each shaded segment with the bounded working strip.",
        ),
        Step(
            "answer",
            "Q",
            ("clip",),
            "Test each candidate under the stated geometric rule.",
        ),
    ),
    query_level=2,
    interfaces=("receiver", "physical endpoint and detached ruler"),
    judgment=FinalJudgment("local"),
    packet_sha256="020431d1fda70606d7a6366ddb4258602f1d6fce8b874b4c2fa86a7662bc8b2e",
    source_positions=(1, 3),
)
