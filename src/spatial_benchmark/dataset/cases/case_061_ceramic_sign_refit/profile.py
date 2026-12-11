"""Proposed source dependency graph for the ceramic refit prototype."""

from spatial_benchmark.dataset.authoring.difficulty import DifficultyProfile, Step

PROFILE = DifficultyProfile(
    sources=(
        "End-frame underside, red rail and physical end-seat depths.",
        "Backed shelves, lips and signed through-hole landmarks on the first pair.",
        "Backed shelves, lips and signed through-hole landmarks on the second pair.",
        "Glazed strip endpoints and through-hole landmarks on the four shuffled faces.",
        "Fixed lettered strip endpoints and top datum in the front survey.",
    ),
    steps=(
        Step(
            "relative_chain",
            "I",
            ("v2", "v3"),
            "Match the two-station projecting profiles to recessed next profiles in the rear frame.",
        ),
        Step(
            "phase",
            "J",
            ("relative_chain", "v1"),
            "Constrain the chain to fit both fixed frame ends, thereby selecting its cyclic phase.",
        ),
        Step(
            "faces",
            "B1",
            ("v2", "v3", "v4"),
            "Invert the back view at the top datum and bind the four painted faces by their paired through-holes.",
        ),
        Step(
            "paint",
            "Q",
            ("phase", "faces", "v5"),
            "For each letter test whether its stroke stays connected through every fitted seam.",
        ),
    ),
    query_level=3,
    packet_sha256="45d0ebc8ebc79d259a5d2a4ac2354b87b81d478f7705b7894c1023f2e29d19d9",
    source_positions=(1, 2, 3, 4, 5),
)
