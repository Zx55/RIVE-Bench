"""Shortest supported source-only geometry."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    packet_sha256="e5ac4f00a0160387150e04463c0c3b0a38d8fd64aefabe4a3d8b0baf243f5905",
    sources=(
        "The energized strip has measured endpoints in the registered source plane.",
        "The near apertures have separate true boundaries and one indexed distance.",
        "The far aperture openings and the receiver plane share an x ruler.",
        "The four strip endpoints share the transverse datum.",
    ),
    steps=(
        Step(
            "mount",
            "B1",
            ("v1", "v2", "v3"),
            "Normalize the independent emitter and mask stations to the receiver depth datum.",
        ),
        Step(
            "illumination",
            "I",
            ("mount",),
            "Solve the emitter-line feasibility for both finite aperture pairs and union their receiver intervals.",
        ),
        Step(
            "verdict",
            "Q",
            ("illumination", "v4"),
            "Require full containment in the illuminated intervals.",
        ),
    ),
    query_level=4,
    judgment=FinalJudgment("feasibility", shortcut="", witness=""),
    interfaces=("near mask", "far mask", "receiver plane"),
    source_positions=(2, 3, 4, 5),
)
