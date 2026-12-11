"""Shortest supported source-only geometry."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    packet_sha256="496012fa6a19991832ee9c526def7749bef7a73009a710c01bc16252f8137162",
    sources=(
        "The installed launch nozzle's direction is fixed by the visible 3-by-4 jig.",
        "The exposed free upper surface separates air and water; the emitter and actual floor levels bracket it.",
        "The installed launch x data and finite bottom window share one register.",
    ),
    steps=(
        Step(
            "transmitted",
            "I",
            ("v1",),
            "Calculate the incoming and transmitted slopes from the registered air jig and indices.",
        ),
        Step(
            "run",
            "J",
            ("transmitted", "v2"),
            "Sum each part's run across the measured air gap and water depth.",
        ),
        Step(
            "verdict",
            "Q",
            ("run", "v3"),
            "Carry the run from each launch slot and test its floor intercept against the window.",
        ),
    ),
    query_level=4,
    judgment=FinalJudgment("feasibility", shortcut="", witness=""),
    interfaces=("air-water boundary", "tank floor window"),
    source_positions=(1, 3, 4),
)
