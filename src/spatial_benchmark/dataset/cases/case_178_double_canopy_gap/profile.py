"""Source dependencies for the existing structural profile."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "Installed follower coupling and its common linear datum shift.",
        "Two orthogonal followers, the shade spans, and the pivots' frame offsets.",
        "Full label footprints on the registered floor strip.",
    ),
    steps=(
        Step(
            "state",
            "I",
            ("v1",),
            "Installed follower coupling and its common linear datum shift.",
        ),
        Step(
            "join",
            "J",
            ("state", "v2", "v3"),
            "Register the applicable fixture to the other source observations.",
        ),
        Step(
            "verdict",
            "Q",
            ("join",),
            "Both endpoints cover the central label, but the leaves separate around a real interior phase.",
        ),
    ),
    query_level=4,
    interfaces=(
        "Physical observation 1",
        "Physical observation 2",
        "Physical observation 3",
    ),
    packet_sha256="7dd5cea6bf16e90f4a4865ca1f1634fde4baf3aa3fe5797ceb02824388db3189",
    source_positions=(1, 3, 4),
    judgment=FinalJudgment(
        kind="interior_events",
        shortcut="Both endpoints cover the central label, but the leaves separate around a real interior phase.",
        witness="Base AC and alternative AB.",
        query_steps=(),
    ),
)
