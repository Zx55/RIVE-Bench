"""Structural feature profile for the released physical evidence."""

from spatial_benchmark.dataset.authoring.difficulty import (
    AliasWitness,
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "First layer face",
        "Cross-face layer slopes",
        "Signed frame witness",
        "Pale seam selecting the layer",
        "Registered bolt plan and survey boundaries",
        "Registered bolt elevation",
    ),
    steps=(
        Step(
            key="signed",
            kind="B2",
            inputs=("v1", "v2", "v3"),
            claim="Transfer the local slope into the common signed frame.",
            alias=AliasWitness(
                alternative="The slot-indexed Y face can be registered in reverse.",
                effect="Answer changes from AB to BC",
                decisive_cue="Signed frame witness",
                nonlocal_resolution=True,
            ),
        ),
        Step(
            key="plane",
            kind="J",
            inputs=("signed", "v4"),
            claim="Determine which surveyed layer is contacted and its plane.",
            alias=None,
        ),
        Step(
            key="verdict",
            kind="Q",
            inputs=("plane", "v5", "v6"),
            claim="Apply the finite geometric verdict to each option.",
            alias=None,
        ),
    ),
    query_level=4,
    interfaces=("cross-face register", "seam contact", "finite sheet"),
    topology="",
    review_notes=(),
    packet_sha256="659b534594d300463fed90e63377bf59981cc72f13dc74202be4e977c3d734ef",
    source_positions=(1, 2, 3, 4, 5, 7),
    judgment=FinalJudgment(
        kind="feasibility",
        shortcut="The slot-indexed Y face can be registered in reverse.",
        witness="Answer changes from AB to BC",
        query_steps=(),
    ),
)
