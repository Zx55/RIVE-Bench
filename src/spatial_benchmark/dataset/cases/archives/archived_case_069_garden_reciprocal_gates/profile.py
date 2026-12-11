"""Structural profile of garden reciprocal gates."""

from spatial_benchmark.dataset.authoring.difficulty import DifficultyProfile, Step

PROFILE = DifficultyProfile(
    packet_sha256="663b6039be82622d7f91994be5f5b24fc6a31c5927257bbc9e8b54731c7a55e0",
    sources=(
        "The east path shows both sides of the first one-way swing gate from the striped mat.",
        "The opposite gate frame reveals which side of the hinge is stopped.",
        "The low bridge image shows the independent levels of the crossing paths.",
        "The exit-side overview assigns each continuation to a lettered end mat.",
    ),
    steps=(
        Step(
            "hand",
            "J",
            ("v1", "v2"),
            "Orient each gate from the hinged leaf and fixed stop on the reachable side.",
        ),
        Step(
            "crossing",
            "I",
            ("v3",),
            "Separate the bridge deck from the independent path beneath it.",
        ),
        Step(
            "link",
            "J",
            ("hand", "crossing"),
            "Build the directed garden graph without a false joined crossing.",
        ),
        Step(
            "answer",
            "Q",
            ("link", "v4"),
            "Find all marked destinations reachable from the entry mat.",
        ),
    ),
    query_level=4,
    interfaces=(
        "striped entrance",
        "first swing gate",
        "second swing gate",
        "bridge and exterior paths",
    ),
    topology="Use each visible hinge stop to orient the edges, then keep the projected crossing split. A has a direct usable gate. D is reached through the longer allowed connector. B and C require either reverse travel or a non-existent crossing junction.",
    source_positions=(1, 3, 4, 5),
)
