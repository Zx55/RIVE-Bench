"""Structural profile of stairwell drop chutes."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    packet_sha256="bac74920c4d834e749c4425eedfd1306d4dd92d3da2e667d2535b2110b9cfe6d",
    sources=(
        "The upper release deck fixes each lettered slot relative to the registered structural columns.",
        "The first shelf photo resolves the nearest aperture and its two edges.",
        "The shelf below has a displaced opening whose apparent match is corrected by the shared right column.",
        "The last deck shows the usable interiors of the bins and their matching labels.",
    ),
    steps=(
        Step(
            "bind",
            "B1",
            ("v1", "v2", "v3"),
            "Transfer the release centers to both shelves using the same fixed structural keys.",
        ),
        Step(
            "clearance",
            "I",
            ("bind",),
            "Compare the registered puck envelope with both apertures, including C's centered narrow rim and the shifted lower gap.",
        ),
        Step(
            "terminal",
            "J",
            ("clearance", "v4"),
            "Check continuing clear trajectories against the matching bin interiors.",
        ),
        Step("answer", "Q", ("terminal",), "Select all unobstructed matching drops."),
    ),
    judgment=FinalJudgment(
        kind="swept_envelope",
        shortcut="Check the center ray through the intermediate shelves.",
        witness="C's aligned bin is visible through the upper slot, whose clear half-width is smaller than the finite puck radius.",
    ),
    query_level=4,
    interfaces=("release deck", "first shelf", "second shelf", "bin level"),
    topology="Transfer each finite puck footprint vertically through both levels in the column frame. C's centered opening provides optical visibility but blocks the puck. The lower opening is offset at B. A and D have clear trajectories into the bins.",
    source_positions=(1, 3, 4, 5),
)
