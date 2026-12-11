"""The reviewed source-only geometric inference and final judgment."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    packet_sha256="564b69bed58b322f47a68d46e9e588f5666dac543dfa3a1009956cc37e03ff8e",
    sources=(
        "The live mirror and sight guide fix both depth and strike lateral readings.",
        "The same guide and strike height appear in a separate keyed view.",
        "The active rack face fixes the missing position along the recovered ray.",
        "The four eye coordinates and the clear window boundaries share the signed Y/Z frame.",
    ),
    steps=(
        Step(
            "sight",
            "B1",
            ("v1", "v2"),
            "Bind the elevation and plan records of the single keyed eye and bounce.",
        ),
        Step(
            "reflected",
            "I",
            ("sight",),
            "Find the physical target ray after reflection.",
        ),
        Step(
            "target",
            "J",
            ("reflected", "v3"),
            "Intersect the reflected ray with the independently registered target rack.",
        ),
        Step(
            "verdict",
            "Q",
            ("target", "v4"),
            "Intersect the four direct rays with the marked opening and check both dimensions.",
        ),
    ),
    query_level=4,
    interfaces=("silver face", "keyed target rack", "direct opening"),
    source_positions=(1, 3, 4, 5),
    judgment=FinalJudgment(kind="feasibility"),
)
