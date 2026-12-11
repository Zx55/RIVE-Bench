from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "One measured physical wheelbase and body silhouette establish the nose–tail passage duration. Speed shown by the drive plate.",
        "The actual keyed cam shoulder and two indexed transition marks, with the shutter high position and start datum.",
        "One marked clock ring supports the four nose crossing times; the synchronizing datum is shared with the fitted cam.",
    ),
    steps=(
        Step(
            "window",
            "B1",
            ("v2", "v3"),
            "Bind the active cam shoulder to the drive signal.",
        ),
        Step(
            "occupation",
            "I",
            ("v1", "v3"),
            "Use the length and speed to obtain whole-body occupation intervals.",
        ),
        Step(
            "contained",
            "Q",
            ("window", "occupation"),
            "Require any counted interval to fit within full high clearance.",
        ),
    ),
    query_level=3,
    source_positions=(1, 2, 4),
    judgment=FinalJudgment(
        "interior_events",
        "Nose-only checks make C look acceptable in the public world at 10.8 s, even though the tail leaves at 12.8 s. The shifted actual cam makes C safe and B early.",
        "default key B, alternate C",
    ),
    packet_sha256="7ea77e41787d25381dbbe65ebaaf5ae8d623a9a4dfbcace8183465dcdfee9b71",
)
