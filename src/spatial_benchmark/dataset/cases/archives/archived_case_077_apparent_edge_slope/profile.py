"""Shortest supported source-only geometry."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    packet_sha256="535cee5185266a47cf76048b42737a234fa36057e079df4f05f8e882b82a9e6e",
    sources=(
        "The x-z survey fixes the signed viewing direction and the image-up orientation.",
        "A and B supply signed x and z offsets from paired physical zeros.",
        "C and D supply independent x and z offsets.",
        "All four image-up spans come from one registered y ruler.",
    ),
    steps=(
        Step(
            "axis",
            "I",
            ("v1",),
            "Determine the horizontal image axis perpendicular to the shown direction.",
        ),
        Step(
            "components",
            "B1",
            ("v2", "v3"),
            "Recover signed X/Z edge vectors from their respective physical end marks.",
        ),
        Step(
            "width",
            "J",
            ("axis", "components"),
            "Project the recovered edge components onto the common image horizontal.",
        ),
        Step(
            "verdict",
            "Q",
            ("width", "v4"),
            "Compare the absolute projected width with the separate image-up span.",
        ),
    ),
    query_level=4,
    judgment=FinalJudgment("feasibility", shortcut="", witness=""),
    interfaces=(),
    source_positions=(1, 2, 4, 5),
)
