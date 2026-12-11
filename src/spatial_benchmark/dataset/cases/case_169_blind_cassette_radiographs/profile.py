"""Structural feature profile for the released physical evidence."""

from spatial_benchmark.dataset.authoring.difficulty import (
    AliasWitness,
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "Registered XY film",
        "Registered XZ film",
        "Registered YZ film",
        "Seated face and stop",
        "Probe bore pattern",
    ),
    steps=(
        Step(
            key="cloud",
            kind="J",
            inputs=("v1", "v2", "v3"),
            claim="Reconstruct the unique ball coordinate pairing.",
            alias=None,
        ),
        Step(
            key="stroke",
            kind="B2",
            inputs=("v4",),
            claim="Select the open face and installed stop.",
            alias=AliasWitness(
                alternative="The installed holder can use the opposite entry.",
                effect="Answer changes from CD to ABD",
                decisive_cue="Seated face and stop",
                nonlocal_resolution=True,
            ),
        ),
        Step(
            key="verdict",
            kind="Q",
            inputs=("cloud", "stroke", "v5"),
            claim="Apply the finite geometric verdict to each option.",
            alias=None,
        ),
    ),
    query_level=4,
    interfaces=("registered film match", "keyed entry face", "finite probe stroke"),
    topology="",
    review_notes=(),
    packet_sha256="eafcdd4875096e5f80d948eec388536803ba96efe400a94a97818d74bb81492a",
    source_positions=(2, 3, 4, 5, 6),
    judgment=FinalJudgment(
        kind="feasibility",
        shortcut="The installed holder can use the opposite entry.",
        witness="Answer changes from CD to ABD",
        query_steps=(),
    ),
)
