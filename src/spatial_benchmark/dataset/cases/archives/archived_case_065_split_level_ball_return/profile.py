"""Structural profile of split level ball return."""

from spatial_benchmark.dataset.authoring.difficulty import (
    AliasWitness,
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    packet_sha256="8adba9babb8ada9288807cf6c20a6947d785152807ff5df01913a339aa9df336",
    sources=(
        "The overhead image binds the lettered starting rails and the two C continuations.",
        "The broad elevation compares the heights at the starting rail joints and their immediate grades.",
        "The collector close-up traces the two C branch ends to distinct trays and D to the red tray.",
        "The local maintenance view past the guard compares both C lip heights to the incoming rail end.",
    ),
    steps=(
        Step(
            "bind",
            "B1",
            ("v1", "v2"),
            "Register the view of the upstream joints to the lettered starts.",
        ),
        Step(
            "eligible",
            "I",
            ("bind",),
            "Reject upstream discontinuities and rising rails.",
        ),
        Step(
            "branch",
            "B2",
            ("v1", "v3", "v4"),
            "Resolve which C rail is flush at the covered pickup and which collector it reaches.",
            alias=AliasWitness(
                "The red and blue rails share C's pickup in plan.",
                "The matching lip changes whether C reaches the red tray.",
                "The close elevation resolves the stacked pickup heights.",
            ),
        ),
        Step(
            "verdict",
            "Q",
            ("eligible", "branch", "v3"),
            "Select continuous downhill paths into the red tray.",
        ),
    ),
    query_level=4,
    interfaces=("inlet balcony", "split-level joints", "covered fork", "collector bay"),
    topology="A route must use a physically connected descending bed through both stages.",
    judgment=FinalJudgment(kind="feasibility"),
    source_positions=(1, 3, 4, 5),
)
