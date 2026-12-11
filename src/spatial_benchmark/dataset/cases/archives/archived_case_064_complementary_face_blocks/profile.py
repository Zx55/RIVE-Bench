"""Pre-evaluation structural difficulty and original evidence positions."""

from spatial_benchmark.dataset.authoring.difficulty import DifficultyProfile, Step

PROFILE = DifficultyProfile(
    packet_sha256="9de80ba3ee5fec5d26a7995744c7ecd8f9e8dbd5c8ffc366a9a37c64e9fa7d89",
    sources=(
        "The near mating face and an offset side window locate four recesses with measured clear depth.",
        "The far block shows four protruding tongues on its face, measured in its local left-to-right order.",
        "Two keyed up arrows and the flush joint orientation determine which tongue faces each recess.",
        "Each of the four labeled probes has visible insertion depth to its collar.",
    ),
    steps=(
        Step(
            "mate",
            "B1",
            ("v1", "v2", "v3"),
            "Remap the opposed face to the same handed reference and line up the four pairs.",
        ),
        Step(
            "clear",
            "I",
            ("mate",),
            "Subtract each matched tongue depth from its recess.",
        ),
        Step(
            "seat",
            "Q",
            ("clear", "v4"),
            "Use strict remaining-depth comparisons to decide which probe can fully engage.",
        ),
    ),
    query_level=3,
    interfaces=("opposed face registration",),
    review_notes=(
        "Treating the two photographed faces as the same facing direction applies the wrong extrusion depths to both rows.",
    ),
    source_positions=(1, 2, 3, 5),
)
