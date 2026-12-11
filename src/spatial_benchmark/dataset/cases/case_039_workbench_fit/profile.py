"""Evidence profile for the frozen workbench originals."""

from spatial_benchmark.dataset.authoring.difficulty import DifficultyProfile, Step

PROFILE = DifficultyProfile(
    sources=(
        "Bin floor contacts, lid, handle, and grout spacing.",
        "Bench opening, front leg contacts, underside, and floor tiles.",
        "The aligned horizontal silhouettes of bin, bench lip and orange stop.",
    ),
    steps=(
        Step("tile_scale", "B0", ("v1", "v2"), "Use the shared tile unit."),
        Step(
            "fit",
            "Q",
            ("tile_scale", "v1", "v2", "v3"),
            "Compare width on the tile grid and depth and height in the side profile.",
        ),
    ),
    query_level=2,
    source_positions=(1, 2, 3),
    review_notes=("Track source clearance margin separately from reasoning depth.",),
    packet_sha256="9fe13681f8fdd274b3e6a1ea6a27c66756df14a8c4a0517f4dad05eb2dec51ce",
)
