"""Evidence profile for the frozen garden camera survey originals."""

from spatial_benchmark.dataset.authoring.difficulty import DifficultyProfile, Step

PROFILE = DifficultyProfile(
    sources=(
        "Terracotta rim's east endpoints and numbered X marks through the first hatch.",
        "The same rim's north endpoints and numbered Y marks through the second hatch.",
        "Four exterior camera-mount centers and their numbered paving coordinates.",
        "Both permanent trellis bays, their jambs, and the X coordinate marks.",
    ),
    steps=(
        Step(
            "rim_corners",
            "I",
            ("v1", "v2"),
            "Recover the four marker positions from orthogonal rim silhouettes in the shared paving chart.",
        ),
        Step(
            "aperture_chart",
            "B0",
            ("v3", "v4"),
            "Use the surveyed coordinates to place each exterior mount relative to the trellis bays.",
        ),
        Step(
            "bundle_visibility",
            "Q",
            ("rim_corners", "aperture_chart"),
            "Check whether the four rays from each mount share an aperture at both slab faces.",
        ),
    ),
    query_level=3,
    interfaces=("First trellis bay to the bed", "Second trellis bay to the bed"),
    review_notes=("Every mount's center ray clears some bay.",),
    packet_sha256="50c09c7ae8f3b977ba0060d906494c6720450ebbfd75ebddf4e0959e81d8486d",
)
