"""Two independently fitted grooves and continuous whole-key clearance."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "Both grooves are surveyed on the same developed angular and height scales.",
        "The mounted key supplies its two angular edges against the common brass zero.",
        "A and B expose their stationary slot edges and finite axial collar bands.",
        "C and D independently expose their slot edges and finite axial bands.",
        "The installed stationary pin and unused adjacent seat identify the active groove.",
    ),
    steps=(
        Step(
            "follower",
            "B1",
            ("v1", "v5"),
            "Bind the one fitted pin to the matching start and groove on the shaft.",
        ),
        Step(
            "turn",
            "I",
            ("follower", "v1"),
            "Invert the material angular groove coordinate into the lift's actual world rotation.",
        ),
        Step(
            "body",
            "I",
            ("turn", "v2"),
            "Compute both swept key edges, preserving its finite width.",
        ),
        Step(
            "critical",
            "J",
            ("body", "v3", "v4"),
            "Find all critical heights inside each collar's occupied axial band.",
        ),
        Step(
            "verdict",
            "Q",
            ("critical",),
            "Reject any traversal with contact, including an internal reversal.",
        ),
    ),
    query_level=4,
    interfaces=(
        "Fitted stationary follower",
        "Dual developed grooves",
        "Whole rotating key",
        "Collar axial bands",
    ),
    packet_sha256="8d6831f3c8b6dc3c02ccb322990409518d02828adeda42249d3c846fb4044085",
    source_positions=(1, 2, 4, 5, 6),
    judgment=FinalJudgment(
        kind="interior_events",
        shortcut="Compare the angular fit only at collar entry and exit.",
        witness="B accepts the full key at both endpoints and strikes by three ticks at the internal round-groove reversal.",
        query_steps=(),
    ),
)
