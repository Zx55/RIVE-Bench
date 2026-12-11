"""Reviewed source-only derivation for first blue with one red strike."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    packet_sha256="83f8c9977d09d11db4728e7f39ad666aeeedeb18b0935115c90be48e6c843f9f",
    sources=(
        "Two sampled working shafts bind signed speeds to the same input motion.",
        "The four mounted starting marks give the red and blue ring phases relative to their fixed strikers.",
        "The actual keyed input stop provides the strict timing cutoff.",
    ),
    steps=(
        Step(
            "rates",
            "I",
            ("v1",),
            "Recover both signed pitches per unit of shared drive.",
        ),
        Step(
            "events",
            "J",
            ("rates", "v2"),
            "Recover first blue and consecutive red event phases from the ring starts.",
        ),
        Step(
            "verdict",
            "Q",
            ("events", "v3"),
            "Require first blue to precede the hard stop and exactly one red event to precede it.",
        ),
    ),
    query_level=4,
    interfaces=("coupled shafts", "striker interfaces", "input cutoff"),
    judgment=FinalJudgment(
        kind="interior_events",
        shortcut="Compare just the first red and first blue hits.",
        witness="C has red events at one and seven before blue at eight. It fails despite satisfying first red before blue.",
    ),
    source_positions=(1, 2, 4),
)
