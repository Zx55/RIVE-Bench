"""Shortest checked-original dependency graph for the tender cords."""

from spatial_benchmark.dataset.authoring.difficulty import DifficultyProfile, Step

PROFILE = DifficultyProfile(
    sources=(
        "Exposed A and C bows with both post shafts and the fixed numbered entrances.",
        "Exposed B and D bows with both post shafts and the fixed numbered entrances.",
        "A and C dyed return-bay connections and the unblocked guide-to-guide reference.",
        "B and D dyed return-bay connections and the unblocked guide-to-guide reference.",
    ),
    steps=(
        Step(
            "bind",
            "B0",
            ("v1", "v2", "v3", "v4"),
            "Bind every bow and return at the same physical numbered sleeve.",
        ),
        Step(
            "trace",
            "I",
            ("bind",),
            "Read the ordered turn sequence from a fixed guide to the other.",
        ),
        Step(
            "retract",
            "Q",
            ("trace", "v3", "v4"),
            "Test if adjacent inverse circles can all retract, leaving the empty reference route.",
        ),
    ),
    query_level=3,
    packet_sha256="cd1137a7783680df4b3b90dc971d3dc4ae75e1ef40da75c320d9f6496f9eb04d",
    source_positions=(1, 2, 3, 4),
)
