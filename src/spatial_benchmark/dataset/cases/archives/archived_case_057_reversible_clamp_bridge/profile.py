"""Pre-evaluation structural difficulty and original evidence positions."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    packet_sha256="282e7f9c7359a56546e9c3b1ac980a89d1d71a0cb1cb887d877bbf70f31d0391",
    sources=(
        "Two colored keyed slots and the chipped corner locate the folded bridge before turnover.",
        "The hinge rail and end stop locate the underside after the flip and carriage move.",
        "Four candidate hook pairs are shown face-on, with keyed engagement colors.",
        "The bridge gap and four pairs of hook lengths are measured on the same pitch.",
    ),
    steps=(
        Step(
            "frame",
            "B0",
            ("v1", "v2"),
            "Recover the two slots' final positions after reflection and translation.",
        ),
        Step(
            "pose",
            "I",
            ("frame", "v3"),
            "Match the ordered hook pairs with the two keyed slot locations.",
        ),
        Step(
            "depth",
            "Q",
            ("pose", "v4"),
            "Reject a short hook that cannot reach its slot from the seated face.",
        ),
    ),
    judgment=FinalJudgment("local"),
    query_level=4,
    interfaces=("left-edge hinge", "carriage stop below bridge"),
    review_notes=(
        "The unstamped pair position is insufficient: reversing the brass and blue ordering or omitting the depth check admits a wrong alternative.",
    ),
    source_positions=(1, 2, 3, 5),
)
