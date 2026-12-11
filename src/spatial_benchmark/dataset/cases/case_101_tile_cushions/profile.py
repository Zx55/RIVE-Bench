"""Structural profile of the four first-return trajectories."""

from spatial_benchmark.dataset.authoring.difficulty import DifficultyProfile, Step

PROFILE = DifficultyProfile(
    packet_sha256="16130c69ad8a124c5801f4361b2986f8ef07cbcdcd72702898830b053052b305",
    sources=(
        "The court records the two finite cushions and the width and height of the tiling.",
        "Each keyed guide shows a signed rise along its measured run.",
        "The insertion rack places each setting at a different station on the entrance.",
        "The keyed receiver rail gives both open half-pitch intervals.",
    ),
    steps=(
        Step(
            "launches",
            "B0",
            ("v2", "v3"),
            "Match each marked guide to the entrance station with the same letter.",
        ),
        Step(
            "return",
            "I",
            ("launches", "v1"),
            "Use the circuit dimensions and finite cushion locations to recover the first return coordinate.",
        ),
        Step(
            "result",
            "Q",
            ("return", "v4"),
            "Check whether the first return falls inside an open receiver bay.",
        ),
    ),
    query_level=1,
    review_notes=(
        "The reflected path to the first return belongs to the inferred geometry. The receiver check is local.",
        "Continuing after a closed-mouth rebound would admit a later arrival.",
    ),
    source_positions=(1, 2, 3, 5),
)
