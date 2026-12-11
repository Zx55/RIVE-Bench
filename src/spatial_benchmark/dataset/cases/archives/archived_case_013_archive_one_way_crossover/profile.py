"""Reviewed source-only derivation for one-way archive crossover."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    packet_sha256="18264b0ba4c472384074fc9e66b65112b875c29b006f9bc6403d84a2ec53e0b2",
    sources=(
        "The south survey shows the fork at S, the J route to A and the wall that keeps C off the J branch.",
        "The north survey shows the route from T through K to B and D, with an end wall beneath T.",
        "The installed ramp joins K to J in one direction, while the upper deck has no stair into the ramp.",
    ),
    steps=(
        Step(
            "separate",
            "B1",
            ("v1", "v2"),
            "Read each lower passage's endpoints and enabled branches, including the separate fork to C from S.",
        ),
        Step(
            "graph",
            "J",
            ("separate", "v3"),
            "Match the labeled J and K landings and add the one-way connection shown on the installed ramp.",
        ),
        Step(
            "closures",
            "I",
            ("graph",),
            "Recover the sets of destinations reached from each starting point through the directed graph.",
        ),
        Step("verdict", "Q", ("closures",), "Return the bays in the intersection."),
    ),
    query_level=4,
    interfaces=("southern path junction", "northern bypass", "directional ramp"),
    judgment=FinalJudgment(kind="feasibility"),
    source_positions=(1, 2, 3),
)
