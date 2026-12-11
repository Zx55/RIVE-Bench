"""Source dependencies for the existing structural profile."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "Both finite windows in each station's carriage-wall slit.",
        "Recorder's enabled spans on the common travel ruler.",
        "Travel limit established by the installed stop.",
    ),
    steps=(
        Step(
            "state",
            "I",
            ("v1",),
            "Both finite windows in each station's carriage-wall slit.",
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
            "Continuing past the fitted stop makes a later second exposure look eligible.",
        ),
    ),
    query_level=4,
    interfaces=(
        "Physical observation 1",
        "Physical observation 2",
        "Physical observation 3",
    ),
    packet_sha256="f77de3939f0616b5801b7945a6e461ed01acfddc19c433e440ce30e4f70a1aab",
    source_positions=(1, 3, 4),
    judgment=FinalJudgment(
        kind="interior_events",
        shortcut="Continuing past the fitted stop makes a later second exposure look eligible.",
        witness="Base D and alternative BD.",
        query_steps=(),
    ),
)
