"""Source dependencies for the existing structural profile."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "Four mats, in their visible order, on the carrier's own ruler.",
        "Both identifiable crate marks and their depths and the installed panel opening.",
        "The attached register moves the mat receiver relative to the shelf's zero.",
    ),
    steps=(
        Step(
            "state",
            "I",
            ("v1",),
            "Four mats, in their visible order, on the carrier's own ruler.",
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
            "The detached datum changes the visible reversal, while ignoring the panel also admits the pair using mat 1.",
        ),
    ),
    query_level=3,
    interfaces=(
        "Physical observation 1",
        "Physical observation 2",
        "Physical observation 3",
    ),
    packet_sha256="f90760e2533a9876d5800684854b9dbeec21ae61aa611173c1e665e85f63e507",
    source_positions=(2, 3, 4),
    judgment=FinalJudgment(
        kind="feasibility",
        shortcut="The detached datum changes the visible reversal, while ignoring the panel also admits the pair using mat 1.",
        witness="Base C and alternative D.",
        query_steps=(),
    ),
)
