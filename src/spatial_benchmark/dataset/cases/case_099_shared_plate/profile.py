"""Structural profile of two finite hold intervals and four relative schedules."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    packet_sha256="591cd54f9ab6b9767395a03811a193601764c22e1152ba6a568741601f547737",
    sources=(
        "The plan shows the shared region, each guide axis and the two fixed start marks.",
        "A matched red test reveals one-tick displacement and front-to-back length.",
        "The matched blue test separately reveals its displacement and length.",
        "The indexed rack shows the absolute departure trigger for each cart under each letter.",
    ),
    steps=(
        Step(
            "approaches",
            "B0",
            ("v1", "v2", "v3"),
            "Match each test cart to its color-coded approach in the shared plan.",
        ),
        Step(
            "occupied",
            "I",
            ("approaches",),
            "Recover each cart's occupancy interval from its leading entry, trailing exit and displacement per tick.",
        ),
        Step(
            "verdict",
            "Q",
            ("occupied", "v4"),
            "Apply the photographed departure times and find continuous occupancy intervals with a positive gap.",
        ),
    ),
    judgment=FinalJudgment(
        kind="interior_events",
        shortcut="Treat a large trigger offset as safe without its sign or compare endpoint frames.",
        witness="B's two finite occupancy windows have a one-tick gap. D's signed windows overlap on [3,4].",
    ),
    query_level=4,
    interfaces=("shared plate where the two guide lanes intersect",),
    review_notes=(
        "Ignoring the red trigger or taking the absolute trigger offset changes the answer. The signed offset belongs to the time comparison.",
    ),
    source_positions=(2, 3, 4, 5),
)
