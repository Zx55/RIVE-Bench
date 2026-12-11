"""Structural profile of pin registration and finite gangway clearance."""

from spatial_benchmark.dataset.authoring.difficulty import DifficultyProfile, Step

PROFILE = DifficultyProfile(
    packet_sha256="2af5220fdfd5915d49269d5e2466a63140010e941ce044e547a269419cfdbfd0",
    sources=(
        "The keyed lane plan provides horizontal pin separations and the widest obstruction footprint.",
        "The inlet socket bank gives seat levels referenced to the same gauge ticks.",
        "The opposite bank reverses lane order and gives its seat levels.",
        "The crossbar probe panel reveals top elevations separately from the plan.",
        "The rigid stock side gauge gives the pin spacing and the underside offset from their centerline.",
    ),
    steps=(
        Step(
            "sockets",
            "B0",
            ("v1", "v2", "v3"),
            "Match the sockets and plan spans by their printed lane letters, regardless of display order.",
        ),
        Step(
            "pose",
            "I",
            ("sockets",),
            "Recover the seated plank segment from the paired pin centers of each lane.",
        ),
        Step(
            "crossbars",
            "B0",
            ("v1", "v4"),
            "Use the lane letters to locate the finite crossbar tops at their measured plan extents.",
        ),
        Step(
            "lanes",
            "Q",
            ("pose", "crossbars", "v5"),
            "Check pin seating and underside clearance at the crossbar edges.",
        ),
    ),
    query_level=3,
    interfaces=("gangway crossing from one basin bank to the other",),
    review_notes=(
        "The printed codes resolve the reversed bank order directly.",
        "For a straight plank, testing the limiting crossbar edges suffices for the finite clearance check.",
    ),
    source_positions=(1, 2, 4, 5, 6),
)
