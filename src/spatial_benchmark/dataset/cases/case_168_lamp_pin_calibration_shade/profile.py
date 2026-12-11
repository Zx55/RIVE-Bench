"""Structural feature profile for the released physical evidence."""

from spatial_benchmark.dataset.authoring.difficulty import (
    AliasWitness,
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "First raised shade calibration",
        "Second raised shade calibration",
        "Fitted shade slot",
        "Floor flag endpoints",
    ),
    steps=(
        Step(
            key="lamp",
            kind="J",
            inputs=("v1", "v2"),
            claim="Recover the fixed lamp by two independent shadow pin alignments.",
            alias=None,
        ),
        Step(
            key="cut",
            kind="B2",
            inputs=("v3",),
            claim="Select the fitted shade cut.",
            alias=AliasWitness(
                alternative="The cut in the fitted shade can change.",
                effect="Answer changes from AC to CD",
                decisive_cue="Fitted shade slot",
                nonlocal_resolution=True,
            ),
        ),
        Step(
            key="verdict",
            kind="Q",
            inputs=("lamp", "cut", "v4"),
            claim="Apply the finite geometric verdict to each option.",
            alias=None,
        ),
    ),
    query_level=4,
    interfaces=("lamp pin calibration", "fitted shade", "flag footprint bounds"),
    topology="",
    review_notes=(),
    packet_sha256="9192839351948dd2602c5edf3bc8ae159915eb78c2d35ca32fc72b170b7a9583",
    source_positions=(1, 2, 4, 5),
    judgment=FinalJudgment(
        kind="feasibility",
        shortcut="The cut in the fitted shade can change.",
        witness="Answer changes from AC to CD",
        query_steps=(),
    ),
)
