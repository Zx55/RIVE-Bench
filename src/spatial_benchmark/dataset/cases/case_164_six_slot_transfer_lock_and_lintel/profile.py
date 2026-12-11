"""Reviewed registered drum and clearance geometry."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "The indexed drum marks give each trial's local entry and its clockwise travel.",
        "The opposed loaded face fixes the signed key registration and required latch gap.",
        "The active bay occupies two adjacent detents and its deck shares the drive height.",
        "The individual load stacks and destination lintels are independently calibrated.",
        "A fitted radial shoe spans a strict interior angular sector and has its own clearance.",
    ),
    steps=(
        Step(
            "frame",
            "B1",
            ("v1", "v2"),
            "Register the loaded key and entry mouth on opposite faces to the same clockwise rim.",
        ),
        Step(
            "latch_path",
            "I",
            ("frame",),
            "Check the working latch and recover the actual interval traversed from entry to stop.",
        ),
        Step(
            "landing",
            "I",
            ("latch_path", "v3", "v4"),
            "Combine the destination detents and final lintel relative to the loaded deck.",
        ),
        Step(
            "sweep",
            "J",
            ("latch_path", "v3", "v4", "v5"),
            "Intersect the finite loaded path with the mounted interior obstructing sector.",
        ),
        Step(
            "verdict",
            "Q",
            ("landing", "sweep"),
            "Require a real latch, valid destination, and all traversed overhead clearance.",
        ),
    ),
    query_level=4,
    interfaces=(
        "Opposed latch",
        "Indexed drum and bay",
        "Deck height",
        "Fixed radial shoe",
    ),
    packet_sha256="ccfe5b11e5a4ddf29a5a1e671057073c95a15168826c48ad6d690e1af8a9513d",
    source_positions=(2, 3, 4, 5, 6),
    judgment=FinalJudgment(
        kind="swept_envelope",
        shortcut="Check the loaded starting and stopping positions and ignore the beam between them.",
        witness="A and B both reach the bay under their lintels. The intervening fitted beam intersects only B.",
        query_steps=(),
    ),
)
