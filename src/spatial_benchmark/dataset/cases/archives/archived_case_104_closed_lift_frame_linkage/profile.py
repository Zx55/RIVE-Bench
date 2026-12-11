"""Shortest reviewed inference from the sufficient originals."""

from spatial_benchmark.dataset.authoring.difficulty import (
    AliasWitness,
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    packet_sha256="6d9791db6773e181f70495b574f6d836af96c3917255c91b99fd10387c12adc1",
    sources=(
        "The top camera registers the window and both legs of each closed loop against the same painted scale.",
        "The exposed hook reaches the selected frame rather than the equally visible unloaded bracket.",
    ),
    steps=(
        Step(
            "frame",
            "B2",
            ("v1", "v2"),
            "Identify which complete rectangular frame follows the loaded hook.",
            alias=AliasWitness(
                "The loaded pin may engage either adjacent bracket.",
                "AC instead of BC would be threaded.",
                "The blue hanger terminates at the frame-specific eye below the lifting rail.",
            ),
        ),
        Step(
            "legs",
            "I",
            ("v1", "frame"),
            "Read both legs of each closed loop relative to the selected frame long sides.",
        ),
        Step(
            "answer",
            "Q",
            ("legs",),
            "Test each candidate under the stated geometric rule.",
        ),
    ),
    query_level=2,
    interfaces=("loaded hanger", "window and closed loops"),
    judgment=FinalJudgment("feasibility"),
    source_positions=(1, 3),
)
