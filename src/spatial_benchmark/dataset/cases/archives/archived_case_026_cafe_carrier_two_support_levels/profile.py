"""Check the actual carrier contact before comparing the whole stack heights."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "The red handling grip registers the installed carrier's two complete runners.",
        "The overhead rack view shows the true pair of full-depth openings in each upper pad and the serving ledge.",
        "A front elevation shows the two real seat levels, whole carrier height, and serving ledge.",
    ),
    steps=(
        Step(
            "orientation",
            "B0",
            ("v1", "v2"),
            "Register the same front direction from the red grip and fixed ledge.",
        ),
        Step(
            "levels",
            "I",
            ("orientation",),
            "Determine whether both full runner strips pass both sides of the upper openings or contact the upper pads.",
        ),
        Step(
            "above",
            "Q",
            ("levels", "v3"),
            "Add carrier height to each resulting support level and compare with the ledge.",
        ),
    ),
    query_level=2,
    source_positions=(1, 3, 4),
    judgment=FinalJudgment("feasibility"),
    packet_sha256="0bcb78530ebce69aee7a70a4501dd7c3aa5c5e1b7b3002d7fa659a08caf0992d",
)
