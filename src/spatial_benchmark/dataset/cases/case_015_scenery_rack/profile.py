"""Evidence profile for the frozen scenery rack originals."""

from spatial_benchmark.dataset.authoring.difficulty import DifficultyProfile, Step

PROFILE = DifficultyProfile(
    sources=(
        "Red borders stop the ochre edge; audience-side toe board.",
        "Ochre borders stop the blue flat and its batten.",
        "Overhead runner ends, audience edge, and candidate strips.",
    ),
    steps=(
        Step("red_order", "I", ("v1",), "Infer red is in front of ochre."),
        Step("blue_order", "I", ("v2",), "Infer ochre is in front of blue."),
        Step(
            "track_order",
            "J",
            ("red_order", "blue_order"),
            "Jointly place the red and blue sockets two track spacings apart.",
        ),
        Step(
            "signed_stage",
            "B1",
            ("track_order", "v3"),
            "Transfer the signed depth difference into the overhead audience frame.",
        ),
        Step("strip", "Q", ("signed_stage", "v3"), "Match the signed line to a strip."),
    ),
    query_level=1,
    review_notes=(
        "Reversing depth preserves the magnitude and selects a different strip.",
    ),
    packet_sha256="669ba17961aa2eb34ec9c13154a7107886c7d86a741007f23f99e931232a4ff0",
)
