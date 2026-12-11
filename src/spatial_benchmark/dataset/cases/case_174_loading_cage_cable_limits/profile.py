"""Source dependencies for the existing structural profile."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "Cable reach and live reel outlet at the guide junction.",
        "All four physically mounted routes in plan, with candidate hooks.",
        "Height rise at the upright guide and the installed cage faces.",
    ),
    steps=(
        Step(
            "state",
            "I",
            ("v1",),
            "Cable reach and live reel outlet at the guide junction.",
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
            "A valid endpoint on the other side of a cage does not make its intermediate guided path clear. Plan length also omits the installed vertical run.",
        ),
    ),
    query_level=4,
    interfaces=(
        "Physical observation 1",
        "Physical observation 2",
        "Physical observation 3",
    ),
    packet_sha256="755f0a7a2be0c382c3f6a9b800b46d0443f97fefef970b3a19737d4252d2a2f1",
    source_positions=(2, 3, 4),
    judgment=FinalJudgment(
        kind="interior_events",
        shortcut="A valid endpoint on the other side of a cage does not make its intermediate guided path clear. Plan length also omits the installed vertical run.",
        witness="Base BD and alternative D.",
        query_steps=(),
    ),
)
