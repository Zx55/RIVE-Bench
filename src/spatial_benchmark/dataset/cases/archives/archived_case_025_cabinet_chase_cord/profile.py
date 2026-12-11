"""Shortest reviewed geometric recovery in the cabinet frame."""

from spatial_benchmark.dataset.authoring.difficulty import DifficultyProfile, Step

PROFILE = DifficultyProfile(
    sources=(
        "The front recess depth and low brass eyelet height in the front-end cabinet frame.",
        "A continuous centimeter tape across the outer cabinet span and both end trims.",
        "The rear recess depth and upper brass eyelet height in the rear-end cabinet frame.",
    ),
    source_positions=(1, 3, 5),
    packet_sha256="145ba4cb2deed7690783d0b73869cba23171f75eb1d5073549afaf1b5dbd0ad9",
    steps=(
        Step(
            "front_offset",
            "B1",
            ("v1", "v2"),
            "Transfer the front recess depth inward from the green end.",
        ),
        Step(
            "rear_offset",
            "B1",
            ("v2", "v3"),
            "Transfer the rear recess depth inward from the brown end.",
        ),
        Step(
            "gap",
            "I",
            ("front_offset", "rear_offset", "v2"),
            "Subtract the two inward depths to recover the hidden separation.",
        ),
        Step(
            "rise",
            "I",
            ("v1", "v3"),
            "Subtract the lower eyelet height from the upper height in the level hall frame.",
        ),
        Step(
            "cord",
            "Q",
            ("gap", "rise"),
            "Compare the diagonal length with the available cords.",
        ),
    ),
    query_level=2,
    interfaces=("front room to side hall", "side hall to rear room"),
    review_notes=(
        "The deeper neighboring recess suggests a shorter cord, and the shallow neighboring recess suggests a longer one.",
        "The original-room apertures conceal all opposite reading marks.",
    ),
)
