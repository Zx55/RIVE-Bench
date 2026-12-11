"""Reviewed minimal geometric argument."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    packet_sha256="a69f0d649f931ead2e587db5a2887012c8a002f6b8b35c27634d8cd1f4e62ddc",
    sources=(
        "The north insert fixture gives the local stop and final fin offset for each setting.",
        "The south insert fixture gives the opposite-face stop and final fin offset for each setting.",
        "The installed keyway and side marks register the insert indices to the shared ring.",
        "Separate witness marks specify the required final fin bearings in the installed frame.",
        "The common ring shows the starting slots, guide rate and occupied angular widths.",
        "Each setting's cam pins give the north and south times of engagement.",
    ),
    steps=(
        Step(
            "local",
            "I",
            ("v1", "v2"),
            "Read two independent local stops and fin offsets for each setting.",
        ),
        Step(
            "frame",
            "B1",
            ("v2", "v3"),
            "Register the two stop indices using the opposite-face keyways.",
        ),
        Step(
            "stops",
            "I",
            ("local", "frame"),
            "Transform the paired stops to a single clockwise reference.",
        ),
        Step(
            "fit",
            "I",
            ("stops", "v4"),
            "Check both fin bearings at the registered stops.",
        ),
        Step(
            "sweep",
            "I",
            ("stops", "v5", "v6"),
            "Find gap extrema when either head starts or stops on the common guide.",
        ),
        Step(
            "verdict",
            "Q",
            ("fit", "sweep"),
            "Keep settings with both fins aligned and full-cycle positive separation.",
        ),
    ),
    query_level=3,
    interfaces=(
        "north insert",
        "south insert",
        "shared ring",
        "indexed engagement cams",
    ),
    source_positions=(1, 2, 3, 5, 6, 7),
    judgment=FinalJudgment(
        kind="interior_events",
        shortcut="Check only registered stop ports and the two final fin bearings.",
        witness="A and C both pass their endpoint constraints. C puts both heads at slot 1 before the south drive engages.",
        query_steps=("sweep",),
    ),
)
