"""Pre-evaluation structural difficulty and original evidence positions."""

from spatial_benchmark.dataset.authoring.difficulty import DifficultyProfile, Step

PROFILE = DifficultyProfile(
    packet_sha256="372784c5984603d20f390099e6470ff4c465ed52570a16fafe6df51c8bf3fa6b",
    sources=(
        "The keyed peg profile exposes the opposite transverse extent at two different shoulder heights.",
        "The guide registration plate fixes the signed center shift at each notch.",
        "Four pairs of opposing stops define the first notch openings.",
        "Four different pairs of stops define clear openings at the second notch.",
    ),
    steps=(
        Step(
            "rebase",
            "B0",
            ("v1", "v2"),
            "Identify the peg sections and carry their offsets to their two guided cross-sections.",
        ),
        Step(
            "edges",
            "I",
            ("rebase",),
            "Propagate center and asymmetric half-width to both side edges at each station.",
        ),
        Step(
            "fit",
            "Q",
            ("edges", "v3", "v4"),
            "Require positive gaps to both sides at both isolated notches.",
        ),
    ),
    query_level=4,
    interfaces=(
        "upper section at first clearance notch",
        "lower foot at second clearance notch",
    ),
    review_notes=(
        "A width-only shortcut misses the lateral asymmetry and misclassifies shifted openings. The question asks for fit at the two isolated notch sections because the route between them is outside the query.",
    ),
    source_positions=(2, 3, 4, 5),
)
