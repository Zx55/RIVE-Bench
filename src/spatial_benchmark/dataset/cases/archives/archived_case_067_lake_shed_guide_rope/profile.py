"""Structural profile of lake shed guide rope."""

from spatial_benchmark.dataset.authoring.difficulty import DifficultyProfile, Step

PROFILE = DifficultyProfile(
    packet_sha256="9a171ac37ed2357da44cc61f498506cc8de02cef7271860b202c00b2eb1fe218",
    sources=(
        "The issued line's matching end collars cap the same length comparison beside the shed.",
        "The guide routes are registered to the lettered hooks. A frame blocking the middle branch cannot be passed through.",
        "The side photo makes the extra length consumed by raised guides visible.",
    ),
    steps=(
        Step(
            "supply",
            "I",
            ("v1",),
            "Recover the one issued line from the round couplers and its measured run.",
        ),
        Step(
            "overlap",
            "B1",
            ("v2", "v3"),
            "Use the hook and frame colors to register the side elevations of the plan guide lanes.",
        ),
        Step(
            "route",
            "I",
            ("overlap",),
            "Reject the vertically intersecting rack and add the concealed climbs to each guide run.",
        ),
        Step(
            "answer",
            "Q",
            ("supply", "route"),
            "Compare each unobstructed guide against the available unstretched line.",
        ),
    ),
    query_level=4,
    interfaces=("shed equipment", "aisle guide frame", "approach hooks"),
    topology="Determine the run and lift along each unobstructed guide, then compare the two components with the issued line. B needs too much line and C is physically obstructed.",
    source_positions=(1, 2, 3),
)
