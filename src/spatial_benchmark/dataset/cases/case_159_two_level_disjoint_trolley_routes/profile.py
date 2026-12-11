"""Opposed registration, hidden launch phase and full-body passage occupancy."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "The installed upper plate identifies the physical passage of each upper route.",
        "The opposite-facing lower insert provides its local port and the head-on registration index.",
        "The height survey compares each head bar with each trolley at the running rail.",
        "The lower transfer survey provides the separate rise and individual lip heights.",
        "The shared lane fixture registers both opposite headings, nose approaches, full trolley lengths and the fixed pace.",
        "The engaged lower-drive dog identifies which of two compatible release seats is active.",
    ),
    steps=(
        Step(
            "ports",
            "B1",
            ("v1", "v2"),
            "Register both directions' ports and recover shared sections.",
        ),
        Step(
            "phase",
            "I",
            ("v5", "v6"),
            "Bind the fitted cam to one lower release time and register the two fixed drives.",
        ),
        Step(
            "occupancy",
            "J",
            ("ports", "phase"),
            "Compare complete nose-entry to tail-exit windows within any common narrow section.",
        ),
        Step(
            "other_clearance",
            "J",
            ("ports", "v3", "v4"),
            "Use the correct running rail for each head bar and the raised lower transfer.",
        ),
        Step(
            "verdict",
            "Q",
            ("occupancy", "other_clearance"),
            "Require clear overhead and no encounter anywhere along both full runs.",
        ),
    ),
    query_level=4,
    interfaces=(
        "Two opposed fitted faces",
        "A single-width shared section",
        "Lower release dog",
        "Running rail and transfer lip",
    ),
    packet_sha256="a33f9303722269a4a09dae07d121c59694281507545f18fe98ff9a230ff169a4",
    source_positions=(1, 2, 4, 5, 6, 7),
    judgment=FinalJudgment(
        kind="interior_events",
        shortcut="Check their distinct parked start and finish positions and skip the occupied time between them.",
        witness="Both A and C clear all geometric endpoints. At the fitted phase, only A clears the whole timed crossing.",
        query_steps=(),
    ),
)
