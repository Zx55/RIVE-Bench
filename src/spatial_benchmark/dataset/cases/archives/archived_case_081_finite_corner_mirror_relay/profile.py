"""The reviewed source-only geometric inference and final judgment."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    packet_sha256="60dd8af7390d6128bf06c1f5ee2d9399e1c7fbe8ebb6fc1ac6dd294ed21f0b38",
    sources=(
        "The eye and label survey fixes two endpoints of the optical path without showing either connection.",
        "The silver survey fixes the reflecting side and the finite span that rejects D.",
        "The brass survey bounds the second reflection independently and rejects A and B.",
    ),
    steps=(
        Step(
            "unfold",
            "I",
            ("v1", "v2", "v3"),
            "Register the common survey coordinates and unfold the target through both planes in reverse encounter order.",
        ),
        Step(
            "fold",
            "I",
            ("unfold",),
            "Trace the observer ray through the first bounce and recover the second physical bounce.",
        ),
        Step(
            "verdict",
            "Q",
            ("fold", "v2", "v3"),
            "Require each station to hit the usable side and finite span of both mirrors in the prescribed order.",
        ),
    ),
    query_level=4,
    interfaces=("first silver strip", "second brass-framed mirror"),
    source_positions=(1, 3, 4),
    judgment=FinalJudgment(kind="feasibility"),
)
