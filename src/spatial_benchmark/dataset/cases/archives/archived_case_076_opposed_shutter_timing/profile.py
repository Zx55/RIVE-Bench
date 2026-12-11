"""Shortest supported source-only geometry."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    packet_sha256="adeef6d0a300ebbbc4898455977e782d9285eb0921fdf3714c6afcda1728bee0",
    sources=(
        "Exposed drive shows equal opposing racks and the fixed half-opening edge gauge.",
        "Near windows locate four registered starting centers.",
        "Far openings locate four starting centers against the same beam height.",
        "The common indexed drive has a visible start and hard stop.",
    ),
    steps=(
        Step(
            "near",
            "I",
            ("v1", "v2"),
            "Derive travel intervals at the near shutter with its shown direction and beam height.",
        ),
        Step(
            "far",
            "I",
            ("v1", "v3"),
            "Derive the opposing shutter's intervals in the same motor travel.",
        ),
        Step(
            "phase",
            "J",
            ("near", "far", "v4"),
            "Intersect the two independent open windows and the bounded stroke.",
        ),
        Step(
            "verdict",
            "Q",
            ("phase",),
            "Test for at least one direct-lit instant of each station.",
        ),
    ),
    query_level=4,
    judgment=FinalJudgment(
        "interior_events",
        shortcut="Check whether each shutter clears the beam in isolation.",
        witness="Both B windows do so, but (0,4) and (6,10) never overlap during any shared drive position.",
    ),
    interfaces=("shared driven rack", "near shutter", "far shutter"),
    source_positions=(1, 2, 3, 4),
)
