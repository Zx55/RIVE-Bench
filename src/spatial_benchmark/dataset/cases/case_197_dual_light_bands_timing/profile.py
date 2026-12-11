"""Reviewed dependency graph for simultaneous moving light windows."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "Side bench registers the fixed emitter, shutter and common receiving-wall planes.",
        "Installed shutter drives show both initial edges, signed two-second movement and the shared end-stop.",
        "Receiver survey shows complete separate strip endpoints in the common frame.",
    ),
    steps=(
        Step(
            "state",
            "I",
            ("v2",),
            "Determine the fitted starting aperture and signed speed for each independent drive.",
        ),
        Step(
            "wall",
            "I",
            ("state", "v1"),
            "Transfer both moving openings to interval-valued light over the wall through point projection.",
        ),
        Step(
            "motion",
            "Q",
            ("wall", "v3"),
            "Intersect the two feasible times for complete simultaneous coverage of each strip.",
        ),
    ),
    query_level=3,
    source_positions=(1, 3, 4),
    packet_sha256="11e29526555d74826802860d21c1cdf94534b23eed520b539a2847dbe014bf36",
    interfaces=(
        "Amber lamp to shutter to receiving sheet",
        "Blue lamp to shutter to receiving sheet",
    ),
    judgment=FinalJudgment(
        "interior_events",
        "Test the strip centers at a shared time.",
        "C and D have a simultaneous lit center but fail the full-strip intersection, whereas A has a strictly positive full-coverage window.",
    ),
)
