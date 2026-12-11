"""Evidence profile for the frozen entryway originals."""

from spatial_benchmark.dataset.authoring.difficulty import DifficultyProfile, Step

PROFILE = DifficultyProfile(
    sources=(
        "Umbrella reflection, folded fabrics, plant, and cushion.",
        "Striped mat center, threshold, jambs, and tiled landing.",
        "Physical bench landmarks, threshold from inside, and corridor obstructions.",
    ),
    steps=(
        Step("bench_end", "B1", ("v1", "v3"), "Unmirror the visible bench landmarks."),
        Step(
            "entry_frame", "B1", ("v2", "v3"), "Register the two sides of the doorway."
        ),
        Step(
            "umbrella",
            "I",
            ("bench_end", "v1"),
            "Recover the hidden umbrella location.",
        ),
        Step(
            "eye",
            "I",
            ("entry_frame", "v2"),
            "Transfer the mat and specified eye height.",
        ),
        Step(
            "visibility",
            "Q",
            ("umbrella", "eye", "v3"),
            "Check the doorway opening and the obstructions on the remaining ray.",
        ),
    ),
    query_level=2,
    interfaces=("Exterior landing to hall via the pictured threshold",),
    packet_sha256="e053c9b2e0e845e2188001029cd0cb161d6a62be1e26c049c20ea75ea12dc892",
)
