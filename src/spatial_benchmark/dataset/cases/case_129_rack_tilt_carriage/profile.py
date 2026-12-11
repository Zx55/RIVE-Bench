"""Shortest calibrated solution graph for the rack-driven tilt carriage."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    packet_sha256="1af1c7e7602b48d0f93b8f8e69398eb0a2f7efad54ea2f93a98e9961589d267d",
    sources=(
        "The side exhibit binds the installed pinion, rack contact, bracket radius, and initial direction.",
        "The same keyed start-to-stop guide fixes the carriage translation.",
        "The station chart places the brass height gauge and four signed station positions.",
    ),
    steps=(
        Step(
            "drive",
            "I",
            ("v1",),
            "The side exhibit binds the installed pinion, rack contact, bracket radius, and initial direction.",
        ),
        Step(
            "positions",
            "B1",
            ("v1", "v2"),
            "The same keyed start-to-stop guide fixes the carriage translation.",
        ),
        Step(
            "limit",
            "I",
            ("v3",),
            "The station chart places the brass height gauge and four signed station positions.",
        ),
        Step(
            "state",
            "J",
            ("drive", "positions", "limit"),
            "Bring the installed motion and the independently observed limits into the common frame.",
        ),
        Step(
            "answer",
            "Q",
            ("state",),
            "Recover the coupled phase and translation, then project the interior high segment into the station frame.",
        ),
    ),
    query_level=4,
    interfaces=("fixed rack", "working bracket", "station gauge"),
    judgment=FinalJudgment(
        kind="interior_events",
        shortcut="Use the swept horizontal range alone or judge only the start and stop poses.",
        witness="The base endpoints have no elevated tip. The interior window admits B, C and D, while A remains below the rail.",
    ),
    source_positions=(1, 2, 4),
)
