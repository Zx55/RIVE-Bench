"""Source dependencies for the existing structural profile."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "Survey of sight stand, portals, and four marked targets.",
        "Inner edges of the installed door.",
        "Inner edges of the installed grille.",
    ),
    steps=(
        Step(
            "state",
            "I",
            ("v1",),
            "Survey of sight stand, portals, and four marked targets.",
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
            "A solver that checks only one of the two finite apertures accepts ABC or BCD.",
        ),
    ),
    query_level=3,
    interfaces=(
        "Physical observation 1",
        "Physical observation 2",
        "Physical observation 3",
    ),
    packet_sha256="083abceaf0be90065c0cb07bc8c12e26fb6ff9278db95c2062de66527bd19948",
    source_positions=(1, 2, 4),
    judgment=FinalJudgment(
        kind="feasibility",
        shortcut="A solver that checks only one of the two finite apertures accepts ABC or BCD.",
        witness="Base BC and alternative ABC.",
        query_steps=(),
    ),
)
