"""Private evidence profile for the reviewed packet."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    packet_sha256="36825c88260fc49a963a0e9402b7e4ac3cdaa10fb6c259ce480423ddb3e02f15",
    sources=(
        "Park aerial, start mat, planted separations and A–D benches.",
        "Low oblique view across the four matching landing seams. Labels register each seam to its nearby lane.",
    ),
    steps=(
        Step(
            "state",
            "I",
            ("v1", "v2"),
            "Associate each paving lane with its landing seam",
        ),
        Step("query", "Q", ("state",), "Test the full lane for a height discontinuity"),
    ),
    query_level=2,
    source_positions=(1, 3),
    topology="All paved branches start at one plaza. Side planters and the stay-on-paving condition force each lane through its sole seam. Flush ramps have equal end elevations; stepped ramps have visible risers of at least 0.21 m.",
    judgment=FinalJudgment("feasibility"),
)
