"""Evidence profile for the frozen hoist transfer originals."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "First laser center with the keyed cover and floor tile seams.",
        "Second laser center relative to the same cover and seams.",
        "Third laser center in the shared tiling.",
        "Keyed floor plates and ordered START and STOP centers.",
        "Amber cover and the center crosses of the two nearby load pads.",
        "Violet cover and the center crosses of the remaining load pads.",
    ),
    steps=(
        Step(
            "survey_frame",
            "B1",
            ("v1", "v2", "v3", "v4"),
            "Register the rotated views using cover studs and grout orientation.",
        ),
        Step(
            "hoist_circle",
            "J",
            ("survey_frame", "v1", "v2", "v3"),
            "Use the three locked-trolley spots to fix the unknown center and radius.",
        ),
        Step(
            "sweep_sector",
            "I",
            ("hoist_circle", "v4"),
            "Form the start-to-stop counterclockwise sector when the trolley is free.",
        ),
        Step(
            "pad_frame",
            "B0",
            ("v4", "v5", "v6"),
            "Identify load-pad views by their amber and violet covers and nearby seams.",
        ),
        Step(
            "reachable_pads",
            "Q",
            ("sweep_sector", "pad_frame"),
            "Check both angular range and radial reach for each pad center.",
        ),
    ),
    judgment=FinalJudgment(
        kind="swept_envelope",
        shortcut="Test only the start and stop orientations.",
        witness="A and C lie strictly inside the supported radial sector while the two endpoint bearings miss them.",
        query_steps=("sweep_sector",),
    ),
    query_level=2,
    packet_sha256="3d4b277ac2be7622b054277ff22f0090d824c2b8a5939e576473a3581448cb46",
)
