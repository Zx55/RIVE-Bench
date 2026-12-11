"""A single keyed binding and one whole-patch check."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    packet_sha256="cee09ae78247b06c7c1bf75a475531a915babc9bc4390e4558c3c20dda307783",
    sources=(
        "The loose face-up flap shows the complete window and both unlike hinge marks.",
        "The shelf photograph shows the matching hinge marks and four full painted patches.",
    ),
    steps=(
        Step(
            "pose",
            "B1",
            ("v1", "v2"),
            "Match the two hinge types in one face-up docking pose.",
        ),
        Step(
            "fit",
            "Q",
            ("pose", "v2"),
            "Compare the full patch boundary to the mounted window rectangle.",
        ),
    ),
    query_level=1,
    source_positions=(1, 3),
    judgment=FinalJudgment("local"),
)
