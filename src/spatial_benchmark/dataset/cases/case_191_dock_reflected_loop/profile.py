"""Evidence graph for a mirror-plane height transfer."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "Still pool photograph registers the reflected loop against water-level fiducials.",
        "Side crop of the common dock axis establishes the actual stem distance and observation height.",
        "Rail rack shows the four marked tops against the water datum.",
    ),
    steps=(
        Step(
            "height",
            "I",
            ("v1", "v2"),
            "Recover loop height by reflecting the view ray at the registered water surface.",
        ),
        Step(
            "rank",
            "Q",
            ("height", "v3"),
            "Rank the four rail heights against the recovered loop height.",
        ),
    ),
    query_level=1,
    source_positions=(1, 2, 4),
    packet_sha256="3454fc77e0c65d48c8d8d178bfd69d8684c0689bfd1677be51570565eefe7c64",
    judgment=FinalJudgment("local"),
)
