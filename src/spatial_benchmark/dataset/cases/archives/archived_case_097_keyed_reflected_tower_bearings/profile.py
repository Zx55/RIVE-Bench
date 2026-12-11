"""Reviewed minimal geometric argument."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    packet_sha256="8bfc87ce6db5140ce83b92e04b4a744da64c3b0511bf97a8247a3d140d05ea44",
    sources=(
        "The four interchangeable heads give different local signed directions.",
        "The installed key rotates the loose heads by a quarter turn in the tower plane.",
        "The tower is surveyed from the back; the linked datum across faces fixes the sign reversal on only one axis.",
        "The two physically separate sector screens each mark their allowed side.",
    ),
    steps=(
        Step("local", "I", ("v1", "v2"), "Read each head arrow in its drawing frame."),
        Step(
            "frame",
            "B1",
            ("v2", "v3"),
            "Find the correct seating and the reflected tower survey axes from the working datum.",
        ),
        Step(
            "recover",
            "I",
            ("local", "frame"),
            "Compose the quarter turn with the face reflection, retaining the order of the operations.",
        ),
        Step(
            "compete",
            "J",
            ("recover", "v4"),
            "Check both spatially distinct allowed bearing half-planes.",
        ),
        Step(
            "verdict",
            "Q",
            ("compete",),
            "Keep directions lying strictly inside both sectors.",
        ),
    ),
    query_level=2,
    interfaces=("head keyway", "tower back-face datum", "two bearing screens"),
    judgment=FinalJudgment(kind="local"),
    source_positions=(1, 3, 4, 5),
)
