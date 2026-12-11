"""The reviewed source-only geometric inference and final judgment."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    packet_sha256="97f9feae5ad8bb2caffc0b5abf027dd17d63c5a85ac328d0adf36488d16c7c7a",
    sources=(
        "Four mounts share a single indicated signed heading, with registered position on the floor plane.",
        "The teal front band shows its own two edges and installed depth.",
        "The amber panel depth and its two edges anchor the other band.",
    ),
    steps=(
        Step(
            "teal",
            "I",
            ("v1", "v2"),
            "Compute the near band span using the station heading and panel-specific signed depth.",
        ),
        Step(
            "amber",
            "I",
            ("v1", "v3"),
            "Compute the independent amber band span in the same image coordinates.",
        ),
        Step(
            "verdict",
            "Q",
            ("teal", "amber"),
            "Require both larger amber width and overlapping horizontal spans.",
        ),
    ),
    query_level=4,
    interfaces=(),
    source_positions=(1, 2, 4),
    judgment=FinalJudgment(kind="feasibility"),
)
