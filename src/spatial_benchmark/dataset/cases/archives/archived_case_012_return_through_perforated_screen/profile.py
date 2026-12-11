"""Minimal evidence dependency for the released packet."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "Eye bank / observer positions at X=0",
        "Label bank / tag centers at X=0",
        "Installed two-slot opaque panel / X=4",
        "Installed mirror plane",
    ),
    steps=(
        Step(
            "pairs", "J", ("v1", "v2"), "Bind each pair between the two marked banks."
        ),
        Step(
            "image",
            "J",
            ("pairs", "v4"),
            "Reflect the target bank behind the measured mirror plane.",
        ),
        Step(
            "cross",
            "J",
            ("image", "v3"),
            "Propagate each ray through distinct outbound and return intersections with the same screen.",
        ),
        Step(
            "verdict",
            "Q",
            ("cross", "v4"),
            "Reject either leg passing through opaque material and reject a missing reflection.",
        ),
    ),
    query_level=4,
    interfaces=("outbound aperture", "reflecting surface", "return aperture"),
    packet_sha256="d05e2391e89b3a9fb475b189012c08341d8960f432f243763c8f7f6149a71d84",
    source_positions=(1, 3, 4, 5),
    judgment=FinalJudgment(
        "feasibility",
        shortcut="Check the eye-to-mirror leg alone",
        witness="Check the eye-to-mirror leg alone: ABD; Check the mirror-to-label leg alone: BCD",
    ),
)
