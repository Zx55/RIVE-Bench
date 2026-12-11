"""Evidence graph for the reflected pennant's height band and sign order."""

from spatial_benchmark.dataset.authoring.difficulty import (
    AliasWitness,
    DifficultyProfile,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "The glass reflects the red tip with both possible pole-depth scales and a backward BIKE plaque.",
        "The lower crop shows the tether entering the clamp on the slate-blue post.",
        "The direct shop elevation shows every lower edge against the shared painted bands and the different plinth levels.",
    ),
    steps=(
        Step(
            "possible_height",
            "B2",
            ("v1",),
            "The reflected tip lies in a different true height band on each support.",
            AliasWitness(
                "The near olive post fits the same reflected tip silhouette with the lower marker interval.",
                "Only the green sign would lie below the lower tip.",
                "The visible tether follows the farther blue post into its clamp.",
            ),
        ),
        Step(
            "support",
            "B1",
            ("v2",),
            "Register the pole carrying the tether to the corresponding reflected bands.",
        ),
        Step(
            "selected_band",
            "J",
            ("possible_height", "support"),
            "Associate the red tip with the far support's cream-to-blue band.",
        ),
        Step(
            "sign_order",
            "Q",
            ("selected_band", "v3"),
            "Rank four sign bottoms in the same height frame and choose the highest below the tip.",
        ),
    ),
    query_level=1,
    source_positions=(1, 2, 4),
    packet_sha256="6c3000e46343cebdfa8abfcbef31bbaae89365f6ab7c244f4059bedd590354c6",
)
