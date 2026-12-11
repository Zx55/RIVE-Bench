"""Structural feature profile for the released physical evidence."""

from spatial_benchmark.dataset.authoring.difficulty import (
    AliasWitness,
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "Green rail and hidden tie",
        "Underside deck tie",
        "Opposite-face registered seam",
        "Landing stop positions",
        "Exit grille, window, and both sign edges in one section",
    ),
    steps=(
        Step(
            key="attach",
            kind="B2",
            inputs=("v1", "v2"),
            claim="Select the green landing tie and origin.",
            alias=AliasWitness(
                alternative="Tie displacement can change while the landing's sign stays fixed.",
                effect="Answer changes from B to A",
                decisive_cue="Underside deck tie",
                nonlocal_resolution=True,
            ),
        ),
        Step(
            key="rear",
            kind="B1",
            inputs=("v3", "v4"),
            claim="Transfer the stop offsets into the signed rear frame.",
            alias=None,
        ),
        Step(
            key="stops",
            kind="J",
            inputs=("attach", "rear"),
            claim="Compose the origin with the signed stop offsets.",
            alias=None,
        ),
        Step(
            key="verdict",
            kind="Q",
            inputs=("stops", "v5"),
            claim="Project both sign endpoints and fit the whole ray interval through both gates.",
            alias=None,
        ),
    ),
    query_level=4,
    interfaces=("landing attachment", "signed rear frame", "finite sightline gates"),
    topology="",
    review_notes=(),
    packet_sha256="39017ac75c90578516e4206c64806505866e90f3dd5c2efbcdf1760f6493cb1f",
    source_positions=(1, 2, 3, 4, 6),
    judgment=FinalJudgment(
        kind="feasibility",
        shortcut="Trace only the center ray of the exit sign.",
        witness="The center admits A and B. A's lower sign ray meets the far jamb.",
        query_steps=(),
    ),
)
