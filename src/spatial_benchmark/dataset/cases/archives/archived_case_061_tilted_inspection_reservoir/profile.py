"""Pre-evaluation structural difficulty and original evidence positions."""

from spatial_benchmark.dataset.authoring.difficulty import DifficultyProfile, Step

PROFILE = DifficultyProfile(
    packet_sha256="81cd435b4546ce92ba88a0ca7479865340f86f39f2849f3c2a73c0fcb0220193",
    sources=(
        "The sealed rectangular chamber initially rests level and the meniscus fixes the average depth.",
        "The tilt fixture and plumb line establish the relative slope direction and rise across the tank.",
        "The same four capped taps have longitudinal positions marked along the tank's indexed rim.",
        "The keyed tap bracket shows the independent heights of the four openings above the tank floor.",
    ),
    steps=(
        Step(
            "average",
            "B0",
            ("v1", "v2"),
            "Transfer the same water volume into the tilted rectangular cross-section without uncovering the floor or reaching the lid.",
        ),
        Step(
            "meniscus",
            "I",
            ("average", "v3"),
            "Recover the local water height at each cap using the plane slope around the midline.",
        ),
        Step(
            "contact",
            "Q",
            ("meniscus", "v4"),
            "Compare each capped mouth with that local free-surface height.",
        ),
    ),
    query_level=4,
    interfaces=("sealed reservoir wall after tilt", "coded caps on tank rim"),
    review_notes=(
        "The physical waterline stays horizontal in the room. Its slope is relative to the tilted tank floor. Reusing the initially horizontal waterline in tank indices, or choosing the opposite tilt sense, yields a different answer.",
    ),
    source_positions=(1, 3, 4, 5),
)
