"""Private source graph and observation roles."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "The seated transmission fixes both synchronous rates and the ring period; the stop bounds the finite number of candidate events.",
        "The two starting phase indices in each keyed drum setup fix the periodic strike and lockout times.",
        "The independent tray window shows when a strike can reach the receiving tray.",
    ),
    steps=(
        Step(
            "drive",
            "I",
            ("v1",),
            "Read the fitted rate ratio, repetition period and stop.",
        ),
        Step(
            "events",
            "I",
            ("drive", "v2"),
            "Lift the two measured starting phases to periodic events in one drive clock.",
        ),
        Step(
            "bounded",
            "J",
            ("events", "v3"),
            "Reject repeated strikes outside the collection window or inside the other drum's moving lockout sector.",
        ),
        Step(
            "verdict",
            "Q",
            ("bounded", "v3"),
            "Count the usable events before the terminal stop.",
        ),
    ),
    query_level=4,
    interfaces=(
        "Keyed timing shaft and terminal stop",
        "Clockwork striker and lockout registers",
        "Tray collection arms on the common drive clock",
    ),
    packet_sha256="a6cbc236715340e2cd714b374913fc995825e44c77f704e06cbdcb6036d6ac2a",
    source_positions=(1, 2, 4),
    judgment=FinalJudgment(
        kind="interior_events",
        shortcut="ignore periodic lockout",
        witness="ignore periodic lockout yields AB; full evaluation yields AD.",
        query_steps=(),
    ),
)
