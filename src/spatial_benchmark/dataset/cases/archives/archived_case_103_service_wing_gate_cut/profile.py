"""Shortest reviewed inference from the sufficient originals."""

from spatial_benchmark.dataset.authoring.difficulty import (
    AliasWitness,
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "The striped mat, arrows and first gates establish the three connections from the incoming junction.",
        "The storage landing shows where the direct approach reaches the final storage gate.",
        "The ribbed bypass handrail and deck continue across the unseen corner into the storage landing.",
    ),
    steps=(
        Step(
            "entry",
            "I",
            ("v1",),
            "Follow A, B and C from the striped mat and identify the clean branch.",
        ),
        Step(
            "storage",
            "I",
            ("v2",),
            "Match the exit gate D to the end of the direct approach.",
        ),
        Step(
            "bypass",
            "B2",
            ("entry", "storage", "v3"),
            "Verify the separately directed path from B into the storage merge.",
            alias=AliasWitness(
                "A blank corner could interrupt the bypass.",
                "Closing C then also cuts storage.",
                "The near and far green deck and handrail meet in the side photograph.",
            ),
        ),
        Step(
            "answer",
            "Q",
            ("bypass",),
            "Test each candidate under the stated geometric rule.",
        ),
    ),
    query_level=2,
    interfaces=("matrix", "controlled entry", "outside storage landing"),
    judgment=FinalJudgment("feasibility"),
    packet_sha256="166fc730ba164c4228d04ada26f8a37b6ac6a8b04c454f2030f9329f51c05962",
    source_positions=(1, 2, 4),
)
