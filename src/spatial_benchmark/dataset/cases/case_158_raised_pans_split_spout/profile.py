"""Reviewed minimal geometric argument."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    packet_sha256="45c5d44eaa473d781f02f9698f1581c4376ba350601ad6977a88fbd5c8da5120",
    sources=(
        "Two tracks carry supply from a high and low outlet, with its rim marked independently.",
        "The common riser shifts the pan rack datum. The keyed insert identifies the higher supply branch.",
        "Each pan has an entry elevation, branch ID, and a raised retaining lip.",
    ),
    steps=(
        Step(
            "register",
            "B1",
            ("v1", "v2"),
            "Resolve the branch identities from the riser and insert.",
        ),
        Step(
            "verdict",
            "Q",
            ("register", "v3"),
            "Compare entry and raised lips in one elevation datum.",
        ),
    ),
    query_level=2,
    interfaces=("split supply", "keyed riser"),
    judgment=FinalJudgment(kind="feasibility"),
    source_positions=(1, 3, 4),
)
