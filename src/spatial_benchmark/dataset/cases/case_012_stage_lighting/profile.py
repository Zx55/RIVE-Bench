"""Evidence profile for the frozen stage lighting originals."""

from spatial_benchmark.dataset.authoring.difficulty import DifficultyProfile, Step

PROFILE = DifficultyProfile(
    sources=(
        "Reflection of the disk near the two sight-hood notches.",
        "Shadow center on the receiver screen and its labeled row coordinates.",
        "Lamp lens and its occupied base on the numbered seam.",
        "Active mirror shoe, brass bearing strip, and workshop grid.",
        "Chalk opening edges and forward arrows of the northbound cart pair.",
        "Chalk opening edges and forward arrows of the eastbound cart pair.",
    ),
    steps=(
        Step(
            "shadow_projection",
            "I",
            ("v2", "v3"),
            "Use the lamp and shadow marks to determine one floor bearing to the disk.",
        ),
        Step(
            "reflected_projection",
            "B1",
            ("v1", "v4"),
            "Reflect the hood bearing at the active mirror plane into the floor frame.",
        ),
        Step(
            "disk_location",
            "J",
            ("shadow_projection", "reflected_projection"),
            "Intersect two independently unbounded bearings to locate the disk.",
        ),
        Step(
            "cart_frame",
            "B0",
            ("v4", "v5", "v6"),
            "Place the chalk marks and arrows in the same keyed deck grid.",
        ),
        Step(
            "catch",
            "Q",
            ("disk_location", "cart_frame"),
            "Test whether the disk projection lies ahead of each cart and within its opening strip.",
        ),
    ),
    query_level=2,
    review_notes=(
        "The shadow-row and unreflected-bearing shortcuts give different cart sets.",
    ),
    packet_sha256="7a1a72376aa2a8429393283fe27c0ce158204cb5cab9a76c16b1398a4f96570a",
)
