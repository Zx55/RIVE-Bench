"""Private source graph and observation roles."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "The marked drive strand wraps around the carrier shaft from the visible input pulley.",
        "The fork-key home position fixes which initial finger extends each way and its physical reach.",
        "Four calibrated overhead bays show the centre and bearing of their fitted stops.",
        "The recess survey shows the usable north and south pocket reach below the turn plane.",
    ),
    steps=(
        Step(
            "sense",
            "I",
            ("v1",),
            "Recover the output rotation sense from the fitted belt and fixed input arrow.",
        ),
        Step(
            "sweep",
            "I",
            ("sense", "v2"),
            "Recover the different directed quarter sectors swept by the two rigid fingers.",
        ),
        Step(
            "stop",
            "J",
            ("sweep", "v3"),
            "Test each stop against both complete swept sectors in the common overhead frame.",
        ),
        Step(
            "seat",
            "I",
            ("sense", "v2", "v4"),
            "Assign the finger lengths to the correct final pockets and test both reaches.",
        ),
        Step(
            "verdict",
            "Q",
            ("stop", "seat"),
            "Require a clear turn and then both fitted pockets.",
        ),
    ),
    query_level=4,
    interfaces=(
        "Fitted belt",
        "Fork-key carrier",
        "Upper stop bays",
        "Lower seating pockets",
    ),
    packet_sha256="4f5a2fd514864e5e4d59a5276785cf8ace8ca38c3baef654ddfedf078a9bf50c",
    source_positions=(1, 2, 4, 5),
    judgment=FinalJudgment(
        kind="interior_events",
        shortcut="Check home and landing orientations but skip the interior sweep.",
        witness="Endpoint-only fitting gives ABD whereas the full fitted sweep gives B.",
        query_steps=(),
    ),
)
