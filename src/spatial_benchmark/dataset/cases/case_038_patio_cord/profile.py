"""Evidence profile for the frozen patio cord originals."""

from spatial_benchmark.dataset.authoring.difficulty import DifficultyProfile, Step

PROFILE = DifficultyProfile(
    sources=(
        "Post foot and cap-shadow center in the numbered patio grid.",
        "Round and triangular tag shadows and the grid under the cord.",
        "Four marked tiles in the same paving after the support was removed.",
    ),
    steps=(
        Step(
            "tile_chart",
            "B0",
            ("v1", "v2", "v3"),
            "Identify the common numbered tile coordinates.",
        ),
        Step(
            "shadow_slope",
            "I",
            ("tile_chart", "v1"),
            "Recover the signed shadow displacement per unit height from the post.",
        ),
        Step(
            "floor_segment",
            "I",
            ("shadow_slope", "v2"),
            "Undo the two shadow displacements at the different public heights.",
        ),
        Step(
            "crossed_tile",
            "Q",
            ("floor_segment", "v3"),
            "Find the tile whose interior the recovered segment crosses.",
        ),
    ),
    query_level=1,
    review_notes=("Using the two shadow endpoints directly would point to D.",),
    packet_sha256="dfa25c97e277fd9cbf48b924716ceb74e66513dd513f456528d7f890f8c0ef3b",
)
