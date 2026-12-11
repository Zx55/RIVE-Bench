"""Identify one drive loop, then reason about the roller's opposite tangents."""

from spatial_benchmark.dataset.authoring.difficulty import (
    AliasWitness,
    DifficultyProfile,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "The wooden pull and the two adjacent brass sleeves on its beaded chain.",
        "Both drum loops in the service panel, with matching striped and plain swatches.",
        "The cloth tangents on the two shared axle levels viewed from the same end.",
    ),
    source_positions=(1, 3, 4),
    packet_sha256="245dea3fa33f0279f27fb6ed0ef5d0b009ed9ea549efbf1108dd9519d501e717",
    steps=(
        Step(
            "driven_roller",
            "B2",
            ("v1", "v2"),
            "Use the complete sleeve shape to identify the marked chain's drum.",
            AliasWitness(
                "The other chain has a single brass sleeve with a matching color.",
                "That chain would lower the plain fabric when pulled down.",
                "The grip crop shows the two sleeves and gap that repeat on the striped drum's chain.",
            ),
        ),
        Step(
            "winding",
            "Q",
            ("driven_roller", "v2", "v3"),
            "Compare the side of the descending chain to the side of the fabric tangent.",
        ),
    ),
    query_level=2,
    review_notes=(
        "The return-side close-up isolates another brass sleeve beyond the main comparison crop.",
        "The continuous closed loops and independent shaft axes are visible on the service side.",
    ),
)
