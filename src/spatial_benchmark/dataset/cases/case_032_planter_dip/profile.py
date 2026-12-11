"""Evidence profile for the frozen planter footing originals."""

from spatial_benchmark.dataset.authoring.difficulty import DifficultyProfile, Step

PROFILE = DifficultyProfile(
    sources=(
        "Inside width and depth of the rectangular tank, with centimeter scales.",
        "Liquid height before immersion on the fixed level-window chart.",
        "Liquid height after immersion on the same fixed chart.",
        "Square-on view of the stone's front width and height.",
        "Fence, center row, socket centers, and work-board rulers.",
    ),
    steps=(
        Step(
            "window_chart",
            "B0",
            ("v2", "v3"),
            "Match the two heights in the fixed level-window ruler chart.",
        ),
        Step(
            "displaced_volume",
            "I",
            ("window_chart", "v1", "v2", "v3"),
            "Use the same-water premise and the observed rise to get the immersed volume.",
        ),
        Step(
            "stone_depth",
            "I",
            ("displaced_volume", "v4"),
            "Recover the unseen rectangular span from volume and front-face area.",
        ),
        Step(
            "board_center",
            "I",
            ("stone_depth", "v5"),
            "Place the footprint center half that span from the stated fence face.",
        ),
        Step(
            "nearest",
            "Q",
            ("board_center", "v5"),
            "Find the nearest socket on the shared row.",
        ),
    ),
    query_level=1,
    review_notes=(
        "The known volume and face area yield the hidden side by propagation.",
        "The native source proof's narrowest nearest-center margin is 4.790 mm.",
    ),
    packet_sha256="e57b1e16ab1cd4dd26abcec7385ce8d369d59c4d0f56b2f479d7cc7210940522",
)
