"""Evidence profile for the verified revised arts center originals."""

from spatial_benchmark.dataset.authoring.difficulty import (
    AliasWitness,
    DifficultyProfile,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "First flight and twin turquoise bars at its upper end.",
        "Shared start of the two middle flights, their risers, and the similar upper plaques.",
        "Last flight and the longer edge tile beside its foot plaque.",
        "Outside wall with two terrace floors, both canopy undersides, and a red datum.",
        "Sills A and C in a straight-on course chart with the red datum strip.",
        "Sills B and D against the same brick courses and red datum strip.",
    ),
    steps=(
        Step(
            "first_connection",
            "B0",
            ("v1", "v2"),
            "Connect the first flight to the shared split-stair approach via the twin bars.",
        ),
        Step(
            "upper_landing",
            "B2",
            ("v2", "v3"),
            "Identify which middle flight continues to the foot of the final flight.",
            alias=AliasWitness(
                alternative="Take the other similar circle-and-strip plaque as the continuation.",
                effect="The lower terrace then admits D instead of B and C.",
                decisive_cue="The long edge tile beside the final-flight plaque singles out the right landing.",
            ),
        ),
        Step(
            "total_rise",
            "I",
            ("first_connection", "upper_landing", "v1", "v2", "v3"),
            "Combine the three full rises using the public level connectors.",
        ),
        Step(
            "exit_band",
            "B0",
            ("total_rise", "v4"),
            "Match the reached course to the corresponding terrace floor and canopy.",
        ),
        Step(
            "sill_chart",
            "B0",
            ("v4", "v5", "v6"),
            "Register window courses to the red strip across the facade photographs.",
        ),
        Step(
            "eligible_sills",
            "Q",
            ("exit_band", "sill_chart"),
            "Test each sill strictly above the reached floor and below its canopy.",
        ),
    ),
    query_level=2,
    interfaces=(
        "Approach flight",
        "Selected middle flight",
        "Final flight to the exit level",
    ),
    topology="The split stair has two plausible upper continuations before the plaque match.",
    review_notes=(
        "Use the replacement packet where the lower terrace and true terrace have different option sets.",
    ),
    packet_sha256="e7a34027c08c0aaf58aff95b991163eec1e7d125967890e4ce084645bf7b0e15",
)
