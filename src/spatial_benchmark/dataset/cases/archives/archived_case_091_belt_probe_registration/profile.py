"""Private source graph and observation roles."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "The square-key sample fixes the installed travel ratio; the round-key spare cannot be mounted.",
        "The probe origin and input travel share the guide datum; the four collar centers are marked by letters.",
    ),
    steps=(
        Step(
            "read_ratio",
            "I",
            ("v1",),
            "Read the movement ratio from the installed belt sample.",
        ),
        Step(
            "verdict",
            "Q",
            ("read_ratio", "v2"),
            "Carry the measured input stroke into the probe frame and register its tip to a collar.",
        ),
    ),
    query_level=1,
    interfaces=("Coupled input and probe sample",),
    packet_sha256="e6abed5e60bb077d6a14a3eca9f3e49177b0dfbe6b55652f9b24ed0bf4c8120f",
    source_positions=(2, 3),
    judgment=FinalJudgment(
        kind="local",
        shortcut="treat input as probe travel",
        witness="treat input as probe travel yields A; full evaluation yields C.",
        query_steps=(),
    ),
)
