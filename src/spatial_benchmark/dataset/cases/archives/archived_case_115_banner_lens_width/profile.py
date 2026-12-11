"""Private profile for width under perspective."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "Samples on the cutting rack carry the four full fabric widths, ordered by matching letter and color.",
        "Rigging layout shows the live socket and keyed rail depths without the hanging fabric widths.",
    ),
    steps=(
        Step(
            "ratios",
            "I",
            ("v1", "v2"),
            "Pair actual width with on-axis forward distance for each face.",
        ),
        Step(
            "compare",
            "Q",
            ("ratios",),
            "Compare the complete image widths normalized by focal length.",
        ),
    ),
    query_level=1,
    source_positions=(2, 3),
    packet_sha256="ab32cc06f37a836bb960e53de16d26855c4b91a4bf9993b0563d186206fd6af5",
    judgment=FinalJudgment("local"),
)
