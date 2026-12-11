"""Structural feature profile for the released physical evidence."""

from spatial_benchmark.dataset.authoring.difficulty import (
    AliasWitness,
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "Cabinet release line",
        "Loose replacement stop lengths",
        "Seated shoulder",
    ),
    steps=(
        Step(
            key="seat",
            kind="B2",
            inputs=("v2", "v3"),
            claim="Bind each stop to the common seated shoulder.",
            alias=AliasWitness(
                alternative="Fitted shoulder can use the exposed handle datum.",
                effect="Answer changes from BD to BCD",
                decisive_cue="Seated shoulder",
                nonlocal_resolution=True,
            ),
        ),
        Step(
            key="verdict",
            kind="Q",
            inputs=("seat", "v1"),
            claim="Apply the finite geometric verdict to each option.",
            alias=None,
        ),
    ),
    query_level=2,
    interfaces=("seated shoulder", "latch travel line"),
    topology="",
    review_notes=(),
    packet_sha256="8a76ff9cf2736db0a4c4962fe4edf70b645fce0851da67a98692393a1d264c23",
    source_positions=(1, 2, 4),
    judgment=FinalJudgment(
        kind="local",
        shortcut="Fitted shoulder can use the exposed handle datum.",
        witness="Answer changes from BD to BCD",
        query_steps=(),
    ),
)
