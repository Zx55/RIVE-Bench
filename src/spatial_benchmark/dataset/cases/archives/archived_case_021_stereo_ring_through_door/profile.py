"""Private evidence dependencies for the stereo doorway question."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "Left high pier shows the ring aligned to the installed ruler on the ruled pane.",
        "Right high pier gives a second independent, registered ring ray.",
        "Short doorway plan shows pier and eye stations, installed wall faces and open door jambs.",
    ),
    steps=(
        Step(
            "rays",
            "I",
            ("v1", "v2", "v3"),
            "Intersect the two registered horizontal rays from fixed high piers to locate the same ring.",
        ),
        Step(
            "see",
            "Q",
            ("rays", "v3"),
            "Check each separate lower eye line at both faces of the finite doorway.",
        ),
    ),
    query_level=2,
    source_positions=(1, 3, 4),
    packet_sha256="6c1bd4ebe62c4e303d767ccba7e29467f46b3fe66502fa28e7128aa31accddfb",
    judgment=FinalJudgment("feasibility"),
)
