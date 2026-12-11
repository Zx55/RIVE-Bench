"""Shortest reviewed inference from the sufficient originals."""

from spatial_benchmark.dataset.authoring.difficulty import (
    AliasWitness,
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    packet_sha256="1026a3b1c2b32be9b121ce6ab7acdbc65f4cc9257ff02f87ed574c663b55cb4f",
    sources=(
        "The specimen view measures both half-dimensions of each candidate against the same scale.",
        "The cabinet view registers the real brace face against the axis and the separate longer ruler.",
    ),
    steps=(
        Step(
            "brace",
            "B2",
            ("v2",),
            "Register the brace face against the pivot and applicable gauge.",
            alias=AliasWitness(
                "The longer ruler makes the shelf back seem like the contact plane.",
                "This admits C, which starts beyond the actual brace.",
                "The internal upright face is visibly in front of the detached reference end.",
            ),
        ),
        Step(
            "motion",
            "I",
            ("v2",),
            "Use the centered fixture and stops to establish the complete constrained angular sweep.",
        ),
        Step(
            "envelope",
            "J",
            ("brace", "motion", "v1"),
            "Connect the measured rectangular section to the turn and physical face.",
        ),
        Step(
            "answer",
            "Q",
            ("envelope",),
            "Test each candidate under the stated geometric rule.",
        ),
    ),
    query_level=2,
    interfaces=("specimen station", "braced cabinet", "centering drive"),
    judgment=FinalJudgment(
        "swept_envelope",
        "Check only the start and end depth.",
        "Box B clears both endpoint poses but its support is 6.3 at a valid intermediate angle against clearance 5.",
    ),
    source_positions=(1, 2),
)
