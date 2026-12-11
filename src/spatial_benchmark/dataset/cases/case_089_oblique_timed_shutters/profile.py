"""Divergent ray crossings, moving openings, and overlap before a common stop."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    packet_sha256="d97465dd1871e2ac63074d0d8b285d2b7007f2b0e3f037691983ba76ca785cb2",
    sources=(
        "Lamp point, distinct shutter stations and target coordinates in the shared horizontal chart.",
        "Both opening shapes and carriage indicators at the synchronized start.",
        "Both translated openings at a single later witness instant.",
        "The mounted hard stop for the common schedule.",
    ),
    source_positions=(1, 2, 3, 5),
    steps=(
        Step(
            "crossings",
            "I",
            ("v1",),
            "Project each source-to-target ray onto both distinct shutter planes.",
        ),
        Step(
            "phase",
            "B0",
            ("v2", "v3", "v4"),
            "Match the keyed mounted shutters and teal carrier across the START, LATER and STOP witnesses.",
        ),
        Step(
            "speed",
            "I",
            ("phase", "v2", "v3"),
            "Read each distinct signed rigid translation over the same interval.",
        ),
        Step(
            "times",
            "I",
            ("crossings", "speed", "v2"),
            "Work out the opening interval at each of the projected crossings.",
        ),
        Step(
            "stop",
            "I",
            ("speed", "v2", "v4"),
            "Derive the common limit from the near carriage's travel before reaching the stop.",
        ),
        Step(
            "intersection",
            "Q",
            ("times", "stop"),
            "Determine whether both shutter planes admit the ray at any common time before the cutoff.",
        ),
    ),
    judgment=FinalJudgment(
        kind="interior_events",
        shortcut="Check each shutter independently or use either synchronized photograph as the only pose.",
        witness="B and C have joint open windows before the common stop. A's windows are disjoint and D's overlap falls after the stop.",
        query_steps=("times",),
    ),
    query_level=4,
    interfaces=("lamp to first shutter plane", "first to second shutter plane"),
)
