"""Shortest calibrated solution graph for the sliding inspection slit."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    packet_sha256="b8212709eeb9fc60b9fcae113265bc0854bc7d6bae61aefbdd9970f0dce88a66",
    sources=(
        "The fixed eye and slit occupy known cells in the keyed floor frame.",
        "Separate transverse start positions and longitudinal depths locate each pair of tray tips.",
        "The stop and arrow fix the signed displacement of the captured tray guide.",
    ),
    steps=(
        Step(
            "drive",
            "I",
            ("v1",),
            "The fixed eye and slit occupy known cells in the keyed floor frame.",
        ),
        Step(
            "positions",
            "B1",
            ("v1", "v2"),
            "Separate transverse start positions and longitudinal depths locate each pair of tray tips.",
        ),
        Step(
            "limit",
            "I",
            ("v3",),
            "The stop and arrow fix the signed displacement of the captured tray guide.",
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
            "Project each moving pin into the slit and intersect the two visibility windows within the travel.",
        ),
    ),
    query_level=4,
    interfaces=("eye datum", "slit", "paired trays"),
    judgment=FinalJudgment(
        kind="interior_events",
        shortcut="Check the end poses or count the time windows of each tip separately.",
        witness="A and C have simultaneous interior visibility despite failing both end poses. B's individual windows are disjoint.",
    ),
    source_positions=(1, 3, 4),
)
