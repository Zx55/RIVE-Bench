"""The two-cue board match and distributed circulation evidence."""

from spatial_benchmark.dataset.authoring.difficulty import (
    AliasWitness,
    DifficultyProfile,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "West loop from the shed to the herb and arbor footboards.",
        "The removed board has the split and gold-colored underside bracket.",
        "The two split boards carry different colored brackets on their far sides.",
        "A break beyond the southern span, and the shared east path to compost and greenhouse.",
    ),
    source_positions=(1, 2, 4, 6),
    packet_sha256="2fd3072614171fe7253dcab2f23d086c29fd79068bee3a62d89f406c0d77078a",
    steps=(
        Step(
            "board_match",
            "B2",
            ("v1", "v2", "v3"),
            "Use the split and the underside-to-fascia bracket match to identify the main drain board.",
            AliasWitness(
                alternative="The split herb board is the removed board.",
                effect="The herb bed becomes isolated while the eastern destinations remain connected.",
                decisive_cue="The north-side close view shows the herb board has a plain bracket.",
            ),
        ),
        Step(
            "cut",
            "I",
            ("v1", "v4", "board_match"),
            "Identify which crossings remain after removing that board.",
        ),
        Step(
            "reachable",
            "Q",
            ("cut", "v1", "v4"),
            "Follow the remaining paths from the potting shed to the four destinations.",
        ),
    ),
    query_level=3,
    interfaces=(
        "shed to west loop",
        "west loop to arbor",
        "west loop to herbs",
        "west loop to east spur",
    ),
    topology="loop and branches",
    review_notes=("The false paving alignment hides a real break behind the pot.",),
)
