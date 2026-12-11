"""Shortest source chain for the two-pivot indexing fixture."""

from spatial_benchmark.dataset.authoring.difficulty import (
    AliasWitness,
    DifficultyProfile,
    Step,
)

PROFILE = DifficultyProfile(
    packet_sha256="9ad17b3dc6db99c5b1e2f3092149b1d41024a657e4e6f60b54e80b20eb19a858",
    sources=(
        "The removable plate and its asymmetric keys expose the indexed hole offsets.",
        "The mounted table exposes the start and stop keys for the first quarter turn.",
        "The guided cross-slide and the eccentric second pivot expose travel and the second turn.",
        "The test bridge exposes fixed tip axes and its machine-frame fiducials.",
    ),
    steps=(
        Step(
            "load",
            "B1",
            ("v1", "v2"),
            "Register the removable plate to the loaded carrier and determine its first signed turn.",
        ),
        Step(
            "transfer",
            "B1",
            ("v2", "v3"),
            "Register the locked translation to the second table through the repeated machine datum.",
        ),
        Step(
            "arrive",
            "B2",
            ("load", "transfer"),
            "Compose the rotations about their own pivots.",
            AliasWitness(
                "Treat their opposite rotations as cancellation about a common pivot.",
                "The incorrect trace selects B.",
                "A steel pivot collar sits one grid index past the arrived centered shoe.",
            ),
        ),
        Step(
            "bridge",
            "B1",
            ("v3", "v4"),
            "Bind the fixed bridge tip axes to the two locating studs of the test table.",
        ),
        Step(
            "entry",
            "Q",
            ("arrive", "bridge"),
            "Check pin entry at all four fixed tip axes.",
        ),
    ),
    query_level=2,
    interfaces=(
        "loading carriage to cross slide",
        "cross slide to indexed test bridge",
    ),
    source_positions=(1, 2, 3, 4),
)
