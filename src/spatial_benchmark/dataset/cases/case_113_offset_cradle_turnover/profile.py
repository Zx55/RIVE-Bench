"""Pre-evaluation structural difficulty and original evidence positions."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    packet_sha256="ffdb01bea33de3bfb7fd947a83fe9a86c6c5d2c7b903078ed683a796fc8c28d2",
    sources=(
        "The two pin tips locate the red and teal transverse positions on the cradle's keyed plan.",
        "An elevation of the same cradle registers both tip heights against its mount.",
        "The two marked axes, quarter-turn signs, carriage travel and roll hinge fix the ordered final transform.",
        "The four indexed receiving sockets each expose a plan center and a corresponding depth stop.",
    ),
    steps=(
        Step(
            "bind",
            "J",
            ("v1", "v2"),
            "Join each color-matched tip's two coordinates and height.",
        ),
        Step(
            "turn",
            "I",
            ("bind", "v3"),
            "Rotate about the first fixed axis, translate, then rotate about the offset second axis.",
        ),
        Step(
            "match",
            "Q",
            ("turn", "v4"),
            "Test simultaneous alignment of the fixed 3D pin tips and socket centers.",
        ),
    ),
    judgment=FinalJudgment("local"),
    query_level=4,
    interfaces=("quarter-turn about the plan axis", "translation to offset roll axis"),
    review_notes=(
        "Projecting onto the socket plate and ignoring the positive roll-relative height admits A; the locked final position forbids lowering into it.",
    ),
    source_positions=(2, 3, 4, 5),
)
