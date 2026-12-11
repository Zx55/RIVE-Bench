"""Structural profile for a single aperture inferred from a calibration ray."""

from spatial_benchmark.dataset.authoring.difficulty import (
    AliasWitness,
    DifficultyProfile,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "The translucent screen shows the amber spot, two green strips, and distinct turquoise and copper framing rails.",
        "Beneath the canopy, the outside view shows the fixed amber lamp in its bolted plinth and the two rail ends.",
        "From above the roof, the yard plan shows the four other fixed lamps and the same booth rail ends.",
    ),
    steps=(
        Step(
            "common_datum",
            "B1",
            ("v1", "v2", "v3"),
            "Register left/right with the framing rails and measure the lamp depths in the one-meter paving grid.",
        ),
        Step(
            "fixed_lamp",
            "B2",
            ("v2", "common_datum"),
            "Bind the amber calibration source to the fixed bolted lamp.",
            AliasWitness(
                "A similar amber lamp appears on a wooden platform.",
                "Using that spare head gives another wall intersection and changes the predicted spots.",
                "The under-porch view shows the fixed bolted plinth, while the extra view exposes the spare lamp's wheels.",
            ),
        ),
        Step(
            "aperture",
            "I",
            ("v1", "fixed_lamp", "common_datum"),
            "Extend the fixed amber lamp-to-spot line through the front wall plane.",
        ),
        Step(
            "projected_spots",
            "Q",
            ("v3", "aperture", "common_datum"),
            "Project the four other lamps through that aperture and test each entire spot between the inside strip edges.",
        ),
    ),
    query_level=3,
    source_positions=(1, 3, 4),
    packet_sha256="8b6d330c97c3a2ab7ed95eb11905053354ebe60ec6cbd1ae439ab672b281f4e2",
)
