"""Evidence profile for the frozen counterweighted screen originals."""

from spatial_benchmark.dataset.authoring.difficulty import DifficultyProfile, Step

PROFILE = DifficultyProfile(
    sources=(
        "Fixed corner, two cord tangents wrapping one moving sheave, and the fixed clamp.",
        "First slide pin relative to rail holes and orange bracket.",
        "Initial plate edges and the vertical datum next to the bracket.",
        "Colored keeper aperture edges on the same vertical datum.",
        "Second slide pin relative to the same rail holes and orange bracket.",
    ),
    steps=(
        Step("cord_route", "I", ("v1",), "Recover the two-run return path."),
        Step(
            "slide_motion",
            "B1",
            ("v2", "v5"),
            "Register the stops to the bracket and recover signed slide displacement.",
        ),
        Step(
            "plate_motion",
            "I",
            ("cord_route", "slide_motion"),
            "Apply the fixed-length condition to recover the signed vertical displacement.",
        ),
        Step(
            "keeper_datum",
            "B0",
            ("v3", "v4"),
            "Locate the plate and apertures against the same vertical holes.",
        ),
        Step(
            "coverage",
            "Q",
            ("plate_motion", "keeper_datum"),
            "Test full enclosure of each aperture by the translated plate edges.",
        ),
    ),
    query_level=2,
    packet_sha256="9221708cd130cda22dc6d0bb7f045210ff6181e741649f649df4ec5070a7d778",
)
