"""Source-only profile before model evaluation."""

from spatial_benchmark.dataset.authoring.difficulty import (
    AliasWitness,
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "Four keyed eye studs on the same reference floor.",
        "Complete near screen edges and front/back thickness in the test room.",
        "The loose far leaf's open slot and asymmetric notch on its local frame.",
        "Full extent of the marked rear strip in the test room.",
        "The shaft's actual asymmetric key, with bound face coordinates.",
    ),
    steps=(
        Step(
            "handedness",
            "B2",
            ("v3", "v5"),
            "Identify which physical face is seated on the reversible shaft.",
            AliasWitness(
                "The same manufactured far leaf rotated into the other physical seat.",
                "A becomes covered instead of seeing through the slot.",
                "The close-up of the seated notch binds the component's actual face.",
                True,
            ),
        ),
        Step(
            "installed_mask",
            "J",
            ("handedness", "v3"),
            "Recover the absolute opaque volume from the fitted orientation and the separate manufactured slot and outer edges.",
        ),
        Step(
            "coverage",
            "Q",
            ("v1", "v2", "installed_mask", "v4"),
            "Check whole-strip coverage by the union of all solid projected segments.",
        ),
    ),
    source_positions=(2, 3, 4, 5, 6),
    review_notes=(
        "Reverse only the seat with the loose geometry fixed, or mirror only the manufactured slot with the front seat fixed. Each completion changes B to AB.",
    ),
    query_level=3,
    interfaces=("near opaque sheet", "far leaf through-slot"),
    judgment=FinalJudgment(
        "interior_events",
        "Both endpoints of A's strip are hidden, but a ray through an interior slot clears both screens.",
        "base B, reversed control A B",
    ),
    packet_sha256="213118061ccb681207607dc4327705a61cead088bf98610ea1688dd10a0d3231",
)
