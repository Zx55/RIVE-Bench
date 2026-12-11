"""Structural feature profile for the released physical evidence."""

from spatial_benchmark.dataset.authoring.difficulty import (
    AliasWitness,
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "Loose cassette tab rail",
        "Fixed receiver slit",
        "Seated cleat engagement",
    ),
    steps=(
        Step(
            key="seat",
            kind="B2",
            inputs=("v1", "v3"),
            claim="Bind the loose tabs to the split latch and fixed rail.",
            alias=AliasWitness(
                alternative="Both seat orientations consistent with all remaining clues.",
                effect="Answer changes from A to BD",
                decisive_cue="Seated cleat engagement",
                nonlocal_resolution=True,
            ),
        ),
        Step(
            key="verdict",
            kind="Q",
            inputs=("seat", "v2"),
            claim="Apply the finite geometric verdict to each option.",
            alias=None,
        ),
    ),
    query_level=2,
    interfaces=("cassette seat", "receiver slit"),
    topology="",
    review_notes=(),
    packet_sha256="23569659559cc1cf0f660bc79c3729ec36e16ff7cfd0c82311aecf8a8518c6a4",
    source_positions=(1, 3, 4),
    judgment=FinalJudgment(
        kind="local",
        shortcut="Both seat orientations consistent with all remaining clues.",
        witness="Answer changes from A to BD",
        query_steps=(),
    ),
)
