"""Shortest calibrated solution graph for the wash-arm hose span."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    packet_sha256="4b0aa91b17029f918996674e2b88b64693c6dc8fbfa2d0394b908acfdd542ed7",
    sources=(
        "The two physical arm stops and common pivot determine a quarter sweep and the radius.",
        "The keyed socket board binds four hookup centers to the same signed pivot datum.",
        "The exposed ends of the matching straight hose show its usable length.",
    ),
    steps=(
        Step(
            "drive",
            "I",
            ("v1",),
            "The two physical arm stops and common pivot determine a quarter sweep and the radius.",
        ),
        Step(
            "positions",
            "B1",
            ("v1", "v2"),
            "The keyed socket board binds four hookup centers to the same signed pivot datum.",
        ),
        Step(
            "limit",
            "I",
            ("v3",),
            "The exposed ends of the matching straight hose show its usable length.",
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
            "Bind the working hose and the arm quadrant, then find the worst reachable span for each socket.",
        ),
    ),
    query_level=4,
    interfaces=("working pivot and stops", "hookup locations", "hose rack"),
    judgment=FinalJudgment(
        kind="interior_events",
        shortcut="Use the larger of the two end-pose spans or replace the bounded arc by an entire circle.",
        witness="A passes both end poses yet the distance maximum occurs in the interior; C's unconstrained antipode is outside the two stops.",
    ),
    source_positions=(1, 3, 4),
)
