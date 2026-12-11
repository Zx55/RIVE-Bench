"""Structural profile for the three complementary trellis originals."""

from spatial_benchmark.dataset.authoring.difficulty import (
    AliasWitness,
    DifficultyProfile,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "The lintel bow and green glazed pot at the trellis's courtyard-left post.",
        "All four trellis fronts, bench starts, and the two ground footprints of the raised beds.",
        "The lintel bow and terracotta pot at the trellis's courtyard-right post.",
    ),
    steps=(
        Step(
            "left_candidates",
            "B2",
            ("v1", "v2"),
            "Carry the signed green-pot observation to the two matching trellis fronts.",
            AliasWitness(
                "The westmost trellis also shows a green pot at its left post.",
                "Its segment-clearance answer is A, B, and C.",
                "The right crop shows terracotta and the westmost right pot is green.",
            ),
        ),
        Step(
            "right_candidates",
            "B1",
            ("v2", "v3"),
            "Carry the signed terracotta-pot observation to the two matching fronts.",
        ),
        Step(
            "marked_opening",
            "J",
            ("left_candidates", "right_candidates"),
            "The courtyard-left green and courtyard-right terracotta pair coincide at the east-inner trellis.",
        ),
        Step(
            "approach_clearance",
            "Q",
            ("marked_opening", "v2"),
            "Compare each straight bench-center approach with both raised flower-bed footprints.",
        ),
    ),
    query_level=2,
    source_positions=(1, 3, 4),
    packet_sha256="395e7eca849e33c6d22de09f4d70dbe996f9a4d3fad910420e830417ab2aebc5",
)
