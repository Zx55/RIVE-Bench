"""Reviewed minimal geometric argument."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    packet_sha256="bc5931b932697dcc0753fd940626a57a03a68ae16602d87a60cb8581c21b3478",
    sources=(
        "The near braces give local foot indices and the width of each proposed support pad.",
        "The far braces face inward. The installed paired keys determine their different origins and handedness.",
        "The installed anchors have independently marked load ratings.",
        "Every setup has its own stop spacing and shares a fixed pad overhang.",
    ),
    steps=(
        Step(
            "local",
            "I",
            ("v1", "v2"),
            "Read local foot assignments on two independently surveyed brace assemblies.",
        ),
        Step(
            "frame",
            "B1",
            ("v2", "v3"),
            "Resolve the opposite face and two index origins from the paired keys.",
        ),
        Step(
            "recover",
            "I",
            ("local", "frame"),
            "Map the two load paths to installed anchors and exclude shared load anchors.",
        ),
        Step(
            "compete",
            "J",
            ("recover", "v4"),
            "Compare the joined anchor capacity and test the marked pad width plus total overhang against each stop span.",
        ),
        Step(
            "verdict",
            "Q",
            ("compete",),
            "Keep both load feasibility and stop clearance.",
        ),
    ),
    query_level=2,
    interfaces=(
        "near brace plate",
        "far opposed brace",
        "load anchors",
        "platform stops",
    ),
    judgment=FinalJudgment(kind="feasibility"),
    source_positions=(1, 2, 3, 4),
)
