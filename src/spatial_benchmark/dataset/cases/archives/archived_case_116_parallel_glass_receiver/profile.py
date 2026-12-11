"""Image evidence graph for the parallel cell and finite guard."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "Pilot trace and the two fitted cell faces fix the true offset.",
        "Four alternative socket positions on the common registered datum.",
        "Finite guard and receiver front view supplies both horizontal intervals.",
    ),
    steps=(
        Step(
            "offset",
            "I",
            ("v1",),
            "Determine incoming/outgoing slope and the offset after passage through the cell.",
        ),
        Step(
            "trace",
            "I",
            ("offset", "v2", "v3"),
            "Transfer the same offset to the four parallel rays at all applicable depths.",
        ),
        Step(
            "pass",
            "Q",
            ("trace", "v3"),
            "Require transit across both guard faces and a strike within the green band.",
        ),
    ),
    query_level=2,
    source_positions=(1, 2, 4),
    packet_sha256="1e91e2fa01da4125c58a6b9f0acf1063fc7593c6638b61ce6f070b292398ac6f",
    judgment=FinalJudgment("feasibility"),
)
