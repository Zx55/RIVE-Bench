"""Reviewed minimal geometric argument."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    packet_sha256="19aa94eab9b6ca27a65a5db22bf63780538342a13b7077feefdcd082102e2711",
    sources=(
        "The loose tripod has one long and one short offset from its center foot.",
        "The installed key establishes an in-plane quarter turn. The two rulers bound usable shelf.",
        "Each tagged placement center is localized in the shelf's grid.",
    ),
    steps=(
        Step(
            "register",
            "B1",
            ("v1", "v2"),
            "Rotate the asymmetric footprint from the loose key to the seated key.",
        ),
        Step(
            "verdict",
            "Q",
            ("register", "v3"),
            "Translate to each center and check strict shelf inclusion.",
        ),
    ),
    query_level=1,
    interfaces=("keyed shelf",),
    judgment=FinalJudgment(kind="feasibility"),
    source_positions=(1, 2, 3),
)
