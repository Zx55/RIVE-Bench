"""Profile of the photographed evidence and required geometric judgments."""

from spatial_benchmark.dataset.authoring.difficulty import DifficultyProfile, Step

PROFILE = DifficultyProfile(
    packet_sha256="c9141becdaa3a0d4f279c5bd9f10a9e23a01653d3fd368469101ff7d51db15de",
    sources=(
        "The left flight exposes its lower flange and indexed landing support.",
        "The right-side underside rises away from the same flange joint.",
        "The labelled cord endpoints appear on two common station and height scales.",
    ),
    steps=(
        Step(
            "underside",
            "J",
            ("v1", "v2"),
            "Recover the complete underside in the marked coordinates from the independently observed flights on either side of the rusty bearing.",
        ),
        Step(
            "fit",
            "Q",
            ("underside", "v3"),
            "Require positive clearance at both anchors and at the kink to guarantee clearance everywhere along both intervals.",
        ),
    ),
    query_level=4,
    interfaces=("left flight underside", "right flight underside"),
    review_notes=(
        "With the other side held fixed, the lower approach changes BD to D and the raised far flight changes BD to BCD.",
    ),
    source_positions=(1, 2, 4),
)
