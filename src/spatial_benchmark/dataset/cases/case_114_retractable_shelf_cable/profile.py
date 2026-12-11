"""Pre-evaluation structural difficulty and original evidence positions."""

from spatial_benchmark.dataset.authoring.difficulty import DifficultyProfile, Step

PROFILE = DifficultyProfile(
    packet_sha256="1804314cdb3f45ccd9aff4f236748b5e3c1f9001a00fbddf3d56aeb41dc013a0",
    sources=(
        "Four colored cord runs join the guides on two different sides of the fixed cabinet frame.",
        "The rear supports show that one path draws one, and the other two, parallel moving spans.",
        "The shelf stop and four free tails can be read from the same socket carrier datum.",
        "The terminal guide requires an orthogonal trip around the fixed bracket plus insertion.",
    ),
    steps=(
        Step(
            "binding",
            "B0",
            ("v1", "v2"),
            "Bind each cord to its effective count of spans stretched by the same shelf motion.",
        ),
        Step(
            "free",
            "I",
            ("binding", "v3"),
            "Subtract the movement-induced length from each finite tail.",
        ),
        Step(
            "reach",
            "Q",
            ("free", "v4"),
            "Subtract the fixed terminal routing and insertion distance before judging socket reach.",
        ),
    ),
    query_level=4,
    interfaces=("shelf rear guide blocks", "socket terminal turn"),
    review_notes=(
        "The matched connector on the passive end does not reveal whether the route consumes one or two sliding spans. Rejecting the shortest tail yields BCD. The shorter A reaches by the one-span guide, and the longer B fails by the two-span guide.",
    ),
    source_positions=(1, 2, 3, 4),
)
