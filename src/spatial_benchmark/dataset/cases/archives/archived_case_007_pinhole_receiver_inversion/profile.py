"""Minimal evidence dependency for the released packet."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "Emitter and pinhole / lateral registration",
        "Source-to-plate and plate-to-receiver distances",
        "Receiver pad rows",
    ),
    steps=(
        Step(
            "ray",
            "I",
            ("v1", "v2"),
            "Invert the lateral source offset about the pinhole with the measured axial ratio.",
        ),
        Step(
            "verdict",
            "Q",
            ("ray", "v3"),
            "Match the propagated point to the receiver pad.",
        ),
    ),
    query_level=2,
    interfaces=("pinhole", "receiver"),
    packet_sha256="7f011d37336497f21c4dbe7f0c414e78fb5605123368596fc858d5b03d3c6a83",
    source_positions=(1, 2, 3),
    judgment=FinalJudgment(
        "local",
        shortcut="Wrong positive rather than inverted offset",
        witness="Wrong positive rather than inverted offset: C",
    ),
)
