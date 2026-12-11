"""Structural profile of the underdetermined local support pattern."""

from spatial_benchmark.dataset.authoring.difficulty import (
    AliasWitness,
    DifficultyProfile,
    Step,
)

PROFILE = DifficultyProfile(
    packet_sha256="f62bb5d74d394a6eaf4c6f2bdf228af794a9d52295ec9f91e83904126c493c6c",
    sources=(
        "The pin rack counts supports in each marked row.",
        "The independent pin rack counts the matching columns.",
        "The eastern keyed viewport exposes a particular raised support.",
        "The western opposite viewport reveals one empty cavity.",
        "The separate overhead exercise lays out four spanning feet pairs.",
    ),
    steps=(
        Step(
            "tallies",
            "J",
            ("v1", "v2"),
            "Constrain the same hidden support grid with independent row and column tallies.",
        ),
        Step(
            "openings",
            "B0",
            ("v3", "v4"),
            "Use the printed row and column marks to register each viewport to a known cell.",
        ),
        Step(
            "supports",
            "B2",
            ("tallies", "openings"),
            "Identify the answer-relevant support pattern by rejecting tally-compatible placements.",
            AliasWitness(
                "A tally-compatible grid with 2Z raised can also have 3W raised and only A supported.",
                "That grid loses C and D relative to the released answer.",
                "The 3W recess is visibly empty. The 2Z raised support also excludes other surviving grids.",
                True,
            ),
        ),
        Step(
            "verdict",
            "Q",
            ("supports", "v5"),
            "Test the mapped contact under both feet of each bridgelet.",
        ),
    ),
    query_level=2,
    review_notes=(
        "The two tally racks admit 27 grids. The 2Z observation alone leaves 5 and 3W alone leaves 8. Combining both leaves one.",
    ),
    source_positions=(1, 2, 3, 4, 6),
)
