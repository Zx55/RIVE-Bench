"""Provisional difficulty annotation for the reviewed necessary observation roles."""

from spatial_benchmark.dataset.authoring.difficulty import (
    AliasWitness,
    DifficultyProfile,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "Overhead view of both brass perimeters and the four perpendicular hoop footprints.",
        "Front elevation of the two brass heights and complete tall hoop profiles.",
        "Side-facing close-up of the two identical graphite hoops' clips and inventory labels.",
        "Under-rail macro with a stand foot and the ribbon visibly cinched onto one rail.",
    ),
    steps=(
        Step(
            "graphite_labels",
            "B2",
            ("v1", "v3"),
            "Associate the otherwise identical labels with the two distinct hoop planes.",
            AliasWitness(
                "The perspective without the side clips allows either C/D assignment.",
                "Exchanging the two labels changes D to C.",
                "C is clipped to the end-on graphite profile while D hangs from the long returned rail.",
            ),
        ),
        Step(
            "tagged_perimeter",
            "B2",
            ("v1", "v2", "v4"),
            "Bind the shared overhead ribbon position to its actual elevation and perimeter.",
            AliasWitness(
                "Both brass south rails occupy the same overhead image line under the ribbon.",
                "The upper attachment changes D to AB while all other source views match.",
                "The low camera can see the knot encircle the lower rail above the visible bearing foot.",
            ),
        ),
        Step(
            "registered_slices",
            "I",
            ("graphite_labels", "tagged_perimeter", "v1", "v2"),
            "Read the oriented hoop cross sections in the selected brass disk's frame.",
        ),
        Step(
            "admissible_piercings",
            "J",
            ("registered_slices", "v1", "v2"),
            "Intersect projected interior support with actual elevation reach for each upright.",
        ),
        Step(
            "direct_links",
            "Q",
            ("admissible_piercings",),
            "Test odd interior passage under the pairwise planar hoop geometry.",
        ),
    ),
    query_level=2,
    source_positions=(1, 3, 4, 5),
    packet_sha256="95d9b5f77b7d5206bff80edd7de650c90d5257dad3ef60f9835347391438cfd7",
)
