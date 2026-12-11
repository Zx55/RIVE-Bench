"""Pre-evaluation structural difficulty and original evidence positions."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    packet_sha256="7e4f8b62b5ddf4e908ba55cb8ea42d1e95e1f5361e0540df5a01a2be13027e49",
    sources=(
        "The driver sequence passes four indexed cam stations and the lower follower reaches three of them.",
        "The inverted return follower can catch a separate drive tooth at just the second stop.",
        "The start image ties each pocket to its own visible axial lane and angular index.",
        "The fixed chute mouth on each lane lies behind a different end index of the stationary rim.",
    ),
    steps=(
        Step(
            "program",
            "B0",
            ("v1", "v2"),
            "Recover signed advance at each successive stop from the two pawl contacts.",
        ),
        Step(
            "advance",
            "I",
            ("program", "v3"),
            "Propagate the net index change through the four captive rotor pockets.",
        ),
        Step(
            "seed",
            "Q",
            ("advance", "v4"),
            "Identify pockets aligned beneath the fixed mouth within their own lane.",
        ),
    ),
    judgment=FinalJudgment("local"),
    query_level=4,
    interfaces=("stroke sequence at drive cam", "separate rotor index and chute"),
    review_notes=(
        "The driver reaches detent 4, which is not the rotor's final angular index. Counting only forward strokes skips the one reverse stroke and misaligns the pockets.",
    ),
    source_positions=(1, 2, 4, 5),
)
