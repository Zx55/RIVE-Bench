"""Specular unfolding, finite physical cover and echo-length comparison."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    Step,
)

PROFILE = DifficultyProfile(
    packet_sha256="e244a2796915050f04863235052dc98b69af3e073aba6c38f85fe1507297bbce",
    sources=(
        "The actual red clapper and three registered courtyard points.",
        "Both finite ends and the plane of the polished reflecting panel.",
        "The acoustic absorber's distinct extent and full height.",
        "The four receiver positions and striped reference.",
    ),
    source_positions=(1, 2, 4, 5),
    steps=(
        Step(
            "panel",
            "B1",
            ("v1", "v2", "v3", "v4"),
            "Use the color-coded corners to orient the signed floor plane across the oblique image and the surveys.",
        ),
        Step(
            "unfold",
            "I",
            ("panel", "v1", "v2"),
            "Reflect the clapper position over the installed mirror plane to create the virtual source.",
        ),
        Step(
            "visibility",
            "I",
            ("unfold", "v2", "v3", "v4"),
            "Reject paths that miss the finite reflector or intersect the red-capped baffle.",
        ),
        Step(
            "arrival",
            "Q",
            ("visibility", "v4"),
            "Compare each surviving reflected path length with the reference length.",
        ),
    ),
    query_level=2,
    interfaces=("courtyard to reflecting panel", "reflected hall path past baffle"),
)
