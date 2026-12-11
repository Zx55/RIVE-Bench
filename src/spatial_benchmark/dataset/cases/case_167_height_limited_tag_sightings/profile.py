"""Structural feature profile for the released physical evidence."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "First registered tag guide",
        "Second registered tag guide",
        "Height-limited installed portal",
        "Station eye pegs",
    ),
    steps=(
        Step(
            key="tag",
            kind="J",
            inputs=("v1", "v2"),
            claim="Intersect the registered 3D sighting rays.",
            alias=None,
        ),
        Step(
            key="verdict",
            kind="Q",
            inputs=("tag", "v3", "v4"),
            claim="Check whether each eye-to-tag ray clears the width and height of the installed aperture.",
            alias=None,
        ),
    ),
    query_level=4,
    interfaces=("two signed sight guides", "door posts", "lintel"),
    topology="",
    review_notes=(
        "The paired world keeps the first guide and changes the second, giving BCD. Keeping the second instead and moving the first eye and opening to y=3 at heights 4 and 4.5 gives AB.",
    ),
    packet_sha256="5e3d4bca599c56cc81477375974149f63018988e6506a7bc1398453321144d73",
    source_positions=(1, 3, 4, 5),
    judgment=FinalJudgment(
        kind="feasibility",
        shortcut="The first ray supports a straight-line alternate tag.",
        witness="Answer changes from B to BCD",
        query_steps=(),
    ),
)
