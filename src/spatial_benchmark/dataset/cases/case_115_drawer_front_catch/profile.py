"""Pre-evaluation structural difficulty and original evidence positions."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    packet_sha256="f7963de90ed102306a6ab6b3093ad7e64a65787b96d7d75cbdd6fba0b4061e68",
    sources=(
        "A low side view bounds the open notch between the drawer-stop flange and the fixed upper lip.",
        "The keyed gauges show each clip's minimum full-jaw width and vertical envelope around its tip.",
        "The front view identifies its four fixed insertion center heights on the same notch datum.",
        "The rear view fixes the installed gate edges and each signed guide offset.",
    ),
    steps=(
        Step(
            "exposure",
            "B0",
            ("v1", "v3"),
            "Locate each fixed clip center within the exposed vertical span after the drawer stops.",
        ),
        Step(
            "window",
            "I",
            ("exposure", "v2"),
            "Allow only the clips whose complete jaw bounds clear both edges and the fixed width.",
        ),
        Step(
            "rear",
            "Q",
            ("window", "v2", "v4"),
            "Carry the complete jaw along its observed guide and test the rear gate edges.",
        ),
    ),
    judgment=FinalJudgment(
        "feasibility", "Check the front notch alone.", "Front-only BD; full path D."
    ),
    query_level=4,
    interfaces=("end-stop notch", "rear guide", "rear gate"),
    review_notes=(
        "Comparing just the centers or one clip edge can admit a clip that cannot fit, even with the correct drawer stop inferred.",
    ),
    source_positions=(2, 3, 4, 5),
)
