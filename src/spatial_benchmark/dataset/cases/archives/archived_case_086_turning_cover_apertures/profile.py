"""Reviewed source-only derivation for turning cover apertures."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    packet_sha256="3b6005d4589e2e7bb887746ce81171ff7a98e5c1a23cb1ffa78a129b54bfc134",
    sources=(
        "The rectangular cover scene fixes its two half-extents about the keyed pivot.",
        "The aperture board shows signed centers and the common full radius.",
        "The installed guide shows exactly which quarter-turn is permitted.",
    ),
    steps=(
        Step(
            "erosion",
            "J",
            ("v1", "v2"),
            "Reduce both finite cover half-extents by the hole radius.",
        ),
        Step(
            "sector",
            "B1",
            ("v3",),
            "Identify the signed quarter-turn and working stop from the keyed guide.",
        ),
        Step(
            "support",
            "I",
            ("erosion", "sector", "v2"),
            "Find the greatest required short and long cover span of each center within the installed sector.",
        ),
        Step(
            "verdict", "Q", ("support",), "Require full coverage over the entire turn."
        ),
    ),
    query_level=4,
    interfaces=("cover pivot and guide", "aperture plane"),
    judgment=FinalJudgment(
        kind="interior_events",
        shortcut="Check the apertures only at the two stop orientations.",
        witness="D passes both endpoint checks but exceeds the short support limit when its center aligns with the cover's rotated short axis.",
        query_steps=("support",),
    ),
    source_positions=(1, 3, 4),
)
