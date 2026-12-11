"""Structural profile for the boardwalk source evidence."""

from spatial_benchmark.dataset.authoring.difficulty import (
    AliasWitness,
    DifficultyProfile,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "A close side elevation shows the rising plank surface and the level stone curb.",
        "A plan photograph shows the rightward bearing as the ramp heads through the shore-side shelter entrance.",
        "An oblique waterfront original relates both deck heights, the four ring centers, the finite sight gaps, and the four canoe endpoints.",
    ),
    steps=(
        Step(
            "height_candidates",
            "B2",
            ("v1", "v3"),
            "The exposed grade rules out the two lower landings but leaves either upper landing.",
            AliasWitness(
                "The other upper station fits the same rise.",
                "Its window admits the orange canoe.",
                "The overhead shore photograph puts the ramp on the opposite bearing.",
            ),
        ),
        Step(
            "bearing_candidates",
            "B1",
            ("v2", "v3"),
            "The ramp heads toward the right as it enters, which maps to the left of the waterfront photo using the shared rust roof vent.",
        ),
        Step(
            "active_ring",
            "J",
            ("height_candidates", "bearing_candidates"),
            "Only the upper station on that side matches both constraints.",
        ),
        Step(
            "boat_extent",
            "Q",
            ("active_ring", "v3"),
            "Compare the projected bow-to-stern span against both jambs and the lower foreground screens.",
        ),
    ),
    query_level=3,
    source_positions=(1, 2, 4),
    packet_sha256="04b9ee26f3c32ea7672f682a0c11b2f76da85ffcd852a2385b5d022b8449417a",
)
