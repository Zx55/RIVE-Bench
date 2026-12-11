"""Reviewed minimal geometric argument."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    packet_sha256="8a1a655e7a48a5b6272d59c96ee920595c152dedc9f4e52eda8f5ccb6349a42e",
    sources=(
        "Four working trays have independently marked area and rim height.",
        "The keyed sleeve joins the next tray on the cross-rack, at the fixed raised datum. The solid insert starts at the marked pedestal height.",
        "The four proposals differ in inlet tray, underwater insert area and physical entry opening height.",
        "The marked fill limits each count five units per tick.",
    ),
    steps=(
        Step(
            "local",
            "I",
            ("v1", "v2"),
            "Read the independently calibrated tray areas and open rim heights.",
        ),
        Step(
            "frame",
            "B1",
            ("v2", "v3"),
            "Use the installed sleeve to identify the mate tray and register its raised datum.",
        ),
        Step(
            "recover",
            "I",
            ("local", "frame"),
            "Find the first open rim over the linked chambers and integrate wetted free volume, including the immersed insert.",
        ),
        Step(
            "compete",
            "J",
            ("recover", "v4"),
            "Require both quantity bounds and confirm the entry is below the limiting rim.",
        ),
        Step(
            "verdict",
            "Q",
            ("compete",),
            "Report the setups passing the three independent tests.",
        ),
    ),
    query_level=2,
    interfaces=(
        "tray rims",
        "coupler sleeve",
        "raised tray",
        "displacement insert",
        "dosing vessel",
    ),
    judgment=FinalJudgment(kind="feasibility"),
    source_positions=(1, 2, 4, 5),
)
