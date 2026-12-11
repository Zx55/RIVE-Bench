"""Structural feature profile for the released physical evidence."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "First hanging plumb direction",
        "Second hanging plumb direction",
        "Face-up trolley orientation",
        "Four support pad sets",
    ),
    steps=(
        Step(
            key="weight",
            kind="J",
            inputs=("v1", "v2"),
            claim="Intersect the two gravity lines for the sign.",
            alias=None,
        ),
        Step(
            key="trolley",
            kind="J",
            inputs=("weight", "v3"),
            claim="Transform the weight projection into the trolley frame.",
            alias=None,
        ),
        Step(
            key="verdict",
            kind="Q",
            inputs=("trolley", "v4"),
            claim="Apply the finite geometric verdict to each option.",
            alias=None,
        ),
    ),
    query_level=4,
    interfaces=("hanging pivot", "trolley registration", "support polygon"),
    topology="",
    review_notes=(),
    packet_sha256="a3cb854ab51031bff56d1e466d82026db1fe880426b24cf4133e478ca4abf3bd",
    source_positions=(1, 2, 3, 5),
    judgment=FinalJudgment(
        kind="feasibility",
        shortcut="A different mass center fits the first free hang.",
        witness="Answer changes from C to A",
        query_steps=(),
    ),
)
