"""Independent slope profiles recover the installed compound swept height."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    packet_sha256="501ea9ed47cf8c9179870c1ce94ee3b1b8b1a4b0d94e7e0824735c63f1c62462",
    sources=(
        "The first lugged wedge shows its signed active ramp and long horizontal reference.",
        "The second wedge shows its own active slope and a different mating lug.",
        "The two rollers at first stop expose distinct ramp onsets and the initial finger-top datum.",
        "Each shoulder shows both its longitudinal span and its actual bottom height.",
    ),
    steps=(
        Step(
            "wedge1",
            "B1",
            ("v1", "v3"),
            "Bind the stamped first ramp to its installed follower and onset.",
        ),
        Step(
            "wedge2",
            "B1",
            ("v2", "v3"),
            "Bind the opposite keyed wedge to its distinct delayed follower.",
        ),
        Step(
            "height",
            "J",
            ("wedge1", "wedge2"),
            "Combine both signed rise profiles along the entire stroke.",
        ),
        Step(
            "sweep",
            "Q",
            ("height", "v3", "v4"),
            "Test the interval-wise greatest height against each shoulder bottom.",
        ),
    ),
    judgment=FinalJudgment(
        kind="interior_events",
        shortcut="Use each shoulder's last pose or compare it with the global maximum lift.",
        witness="The piecewise rise must exceed the B or D shoulder bottom before the finger leaves that shoulder's finite x-span.",
    ),
    query_level=4,
    interfaces=("main slide to upper follower",),
    source_positions=(1, 2, 3, 4),
)
