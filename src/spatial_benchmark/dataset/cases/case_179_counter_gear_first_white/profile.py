"""Source dependencies for the existing structural profile."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "Drive sense and the operating white/green gear periods.",
        "Indexed green and white strike positions in each setup.",
        "Independent receiving-slot intervals and shutdown stops.",
    ),
    steps=(
        Step(
            "state",
            "I",
            ("v1",),
            "Drive sense and the operating white/green gear periods.",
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
            "A first-green-only approximation misses a gated repeat. An ungated count rejects the same setup because it includes one strike that the slot cannot receive.",
        ),
    ),
    query_level=4,
    interfaces=(
        "Physical observation 1",
        "Physical observation 2",
        "Physical observation 3",
    ),
    packet_sha256="53831c821eed87742174fba37597c7fca7b41c3b8274a4f468b428db87834da5",
    source_positions=(1, 2, 4),
    judgment=FinalJudgment(
        kind="interior_events",
        shortcut="A first-green-only approximation misses a gated repeat. An ungated count rejects the same setup because it includes one strike that the slot cannot receive.",
        witness="Base BCD and alternative AB.",
        query_steps=(),
    ),
)
