"""Proposed dependency graph for the five ribbon-edge originals."""

from spatial_benchmark.dataset.authoring.difficulty import DifficultyProfile, Step

PROFILE = DifficultyProfile(
    sources=(
        "Left return with its single-hole green tags, local colored tracer and plaque.",
        "Right return with its double-hole green tags, local colored tracer and plaque.",
        "Upper ribbon run with the keyed mouths, brass clasps and millimetre rule.",
        "Lower ribbon run with the keyed mouths, silver clasps and millimetre rule.",
        "The detached stock of edging tape on a separate millimetre gauge.",
    ),
    steps=(
        Step(
            "register_mouths",
            "B1",
            ("v1", "v2", "v3", "v4"),
            "Bind the single and double mouth keys and their fixed green side across the two surveys.",
        ),
        Step(
            "edge_components",
            "I",
            ("register_mouths", "v1", "v2"),
            "Compose the preserved left attachment and swapped right attachment into one continuous edge.",
        ),
        Step(
            "clasp_spans",
            "I",
            ("register_mouths", "v3", "v4"),
            "Read both signed clasp sides and all clasp-to-mouth edge spans.",
        ),
        Step(
            "tape_join",
            "Q",
            ("edge_components", "clasp_spans", "v5"),
            "Compare the shortest compatible rim route for each pair with the available tape.",
        ),
    ),
    interfaces=("Left physical return", "Right physical return"),
    query_level=3,
    packet_sha256="d8eabe2229a96cedbae03a9285a7b8c6032247e0e579e09c7d991ea92298d7d1",
    source_positions=(1, 2, 3, 4, 5),
)
