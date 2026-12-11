"""Source dependencies for the existing structural profile."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "Direction of the fitted starter guide, before the rail continues around the loop.",
        "Socket and actual rectangular table footprints, on the same datum.",
        "Marked rail band width about the nominal centerline.",
    ),
    steps=(
        Step(
            "state",
            "I",
            ("v1",),
            "Direction of the fitted starter guide, before the rail continues around the loop.",
        ),
        Step(
            "join",
            "J",
            ("state", "v2", "v3"),
            "Register the applicable fixture to the other source observations.",
        ),
        Step(
            "verdict",
            "Q",
            ("join",),
            "A single representative point misses a rail-band crossing even when that point clears the rail.",
        ),
    ),
    query_level=3,
    interfaces=(
        "Physical observation 1",
        "Physical observation 2",
        "Physical observation 3",
    ),
    packet_sha256="93011f1bf18f37912352ea37307fe85991fa0dd8aed4f82f809da1317ee97e9c",
    source_positions=(1, 3, 4),
    judgment=FinalJudgment(
        kind="feasibility",
        shortcut="A single representative point misses a rail-band crossing even when that point clears the rail.",
        witness="Base AB and alternative ABD.",
        query_steps=(),
    ),
)
