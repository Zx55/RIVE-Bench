"""Source dependencies for the existing structural profile."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "Banner depths and actual horizontal spans from the common booth viewpoint.",
        "Attached near window geometry and the reticle interval.",
        "The installed central blocker span and its depth.",
    ),
    steps=(
        Step(
            "state",
            "I",
            ("v1",),
            "Banner depths and actual horizontal spans from the common booth viewpoint.",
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
            "A banner can clear both apparent edge tests and have a wider overall hull, yet the central panel splits it and removes enough width to change the verdict.",
        ),
    ),
    query_level=4,
    interfaces=(
        "Physical observation 1",
        "Physical observation 2",
        "Physical observation 3",
    ),
    packet_sha256="782b2b0d6dc6cf5f50bbad09d16a7dbbd3c6ead9d96854f2cba7388266244c02",
    source_positions=(1, 2, 4),
    judgment=FinalJudgment(
        kind="interior_events",
        shortcut="A banner can clear both apparent edge tests and have a wider overall hull, yet the central panel splits it and removes enough width to change the verdict.",
        witness="Base CD and alternative ABCD.",
        query_steps=(),
    ),
)
