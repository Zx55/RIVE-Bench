"""Shortest reviewed inference from the sufficient originals."""

from spatial_benchmark.dataset.authoring.difficulty import (
    AliasWitness,
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    packet_sha256="86f0fadc768344e46847173a081c9557c5813bd2ff5b63fcc8d636457f5e2bf2",
    sources=(
        "The near roof shows the mat, two connected upper walks and the marked lower stops.",
        "The wide exterior view identifies the far stair cluster beyond the single approach.",
        "The side beneath the awning shows whether the two apparent landing edges are physically connected.",
    ),
    steps=(
        Step("near", "I", ("v1",), "Trace the two near cycles from the striped mat."),
        Step(
            "far",
            "I",
            ("v2",),
            "Identify both marked stops in the far cycle and its approach stair.",
        ),
        Step(
            "joint",
            "B2",
            ("near", "far", "v3"),
            "Select the genuinely separate landing rather than an apparent common landing.",
            alias=AliasWitness(
                "The concealed level change may include a connecting flight.",
                "The far cycle can then be visited without repeating its approach.",
                "Below the awning the side original shows separated rail ends and no stair.",
            ),
        ),
        Step(
            "answer",
            "Q",
            ("joint",),
            "Test each candidate under the stated geometric rule.",
        ),
    ),
    query_level=2,
    interfaces=("near and east runs", "stair bridge", "upper cycle", "covered landing"),
    judgment=FinalJudgment("feasibility"),
    source_positions=(2, 3, 4),
)
