"""Evidence structure for directed loading access across repeated landings."""

from spatial_benchmark.dataset.authoring.difficulty import (
    AliasWitness,
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    packet_sha256="e4e17ebf8ddc6de249ee3f1c278731cef7ad34e5b06f72ac1e9d99cb20ffd743",
    sources=(
        "The yard has a passage through A and a separate barred loading door.",
        "A side branch from just after A climbs up to the shared gallery.",
        "The side section separates the joined violet landing from the high green landing.",
        "The landings register against the C and D thresholds and blue store.",
        "The gallery transfer arrows point toward the landings and the separate store arrow points out.",
    ),
    steps=(
        Step(
            "landing",
            "B2",
            ("v2", "v3", "v4"),
            "Bind the physically joined deck lip to its door-to-door segment.",
            AliasWitness(
                "The similarly built green landing could appear joined in a square-on plan.",
                "The alternate grade puts C on every route.",
                "The side section shows the continuous violet deck and the gap above the green footway.",
                True,
            ),
        ),
        Step(
            "direction",
            "B2",
            ("v4", "v5"),
            "Register the store entrance and directional gallery edges.",
            AliasWitness(
                "An apparent joined return to the store could admit inward passage.",
                "Allowing that reverse direction leaves A as the only cut.",
                "The arrow on the store's return points toward the gallery.",
                True,
            ),
        ),
        Step(
            "open_graph",
            "J",
            ("v1", "landing", "direction"),
            "Join all walkable sections and remove the closed loading door.",
        ),
        Step(
            "answer",
            "Q",
            ("open_graph",),
            "Test directed yard-to-store reachability after each isolated closure.",
        ),
    ),
    judgment=FinalJudgment("feasibility"),
    query_level=4,
    interfaces=("yard entry", "gallery fork", "paired landings", "store exit"),
    topology="The side branch rejoins after B and C. The store ramp serves only outward travel.",
    source_positions=(2, 3, 4, 5, 6),
)
