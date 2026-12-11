"""Proposed checked-original dependency graph for the pigment-history item."""

from spatial_benchmark.dataset.authoring.difficulty import DifficultyProfile, Step

PROFILE = DifficultyProfile(
    sources=(
        "One-dot keyed green cover and matching print ear after the shared spray.",
        "Two-dot keyed amber cover and matching print ear after the shared spray.",
        "Three-dot keyed rust cover and matching print ear after the shared spray.",
        "Three complete cleaned cover outlines in matching opaque gridded artwork trays.",
        "Four unpainted medallions in the same registration frame.",
    ),
    steps=(
        Step(
            "protected_surfaces",
            "I",
            ("v1", "v2", "v3"),
            "Recover the covers above the printed sheet from the colored upper faces of the isolated pairs.",
        ),
        Step(
            "frame_transfer",
            "B1",
            ("v1", "v2", "v3", "v4", "v5"),
            "Bind the marked physical ears to their actual cover footprints and align the frame marks.",
        ),
        Step(
            "upper_regions",
            "I",
            ("protected_surfaces", "frame_transfer"),
            "Combine the projected footprints of the actual upper covers.",
        ),
        Step(
            "hidden_discs",
            "Q",
            ("upper_regions", "v5"),
            "Check each complete printed disc for an open uncovered point or full opaque coverage.",
        ),
    ),
    query_level=2,
    packet_sha256="0ace28c20461ef56e08ac42d53ec737fff08c97d34d7b897faeaebd653f36a24",
    source_positions=(1, 2, 3, 4, 5),
)
