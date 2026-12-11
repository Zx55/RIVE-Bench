"""Structural feature profile for the released physical evidence."""

from spatial_benchmark.dataset.authoring.difficulty import (
    AliasWitness,
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "Tray row reference",
        "Projected cable routing under rear skirt",
        "Signed side anchor",
        "Empty outer stop pockets",
    ),
    steps=(
        Step(
            key="hand",
            kind="B2",
            inputs=("v2", "v3"),
            claim="Transfer the two observed cable branches to the tray frame.",
            alias=AliasWitness(
                alternative="Cable-to-tray signed correspondence unresolved.",
                effect="Answer changes from D to B",
                decisive_cue="Signed side anchor",
                nonlocal_resolution=True,
            ),
        ),
        Step(
            key="park",
            kind="J",
            inputs=("hand", "v4"),
            claim="Exclude the two visibly empty outer pockets.",
            alias=None,
        ),
        Step(
            key="verdict",
            kind="Q",
            inputs=("park", "v1"),
            claim="Select the tray directly below the feasible stop.",
            alias=None,
        ),
    ),
    query_level=2,
    interfaces=(
        "repeated pulleys",
        "signed tray registration",
        "open pocket visibility",
    ),
    topology="",
    review_notes=(),
    packet_sha256="3d6a4b6317a9040120feed81f4d5cfea5a6f46db76b6e0f8739eabf0d4db001e",
    source_positions=(1, 2, 3, 5),
    judgment=FinalJudgment(
        kind="local",
        shortcut="Cable-to-tray signed correspondence unresolved.",
        witness="Answer changes from D to B",
        query_steps=(),
    ),
)
