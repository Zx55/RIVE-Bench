"""Observed stud registration followed by two distinct shelf bounds."""

from spatial_benchmark.dataset.authoring.difficulty import (
    AliasWitness,
    DifficultyProfile,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "The whole visible shelf span and the sample carton's forward-facing width.",
        "The square stud and larger rear washer on the mounted divider flange.",
        "Both stud pairs at separate transverse positions above the opaque shelf.",
    ),
    source_positions=(1, 2, 4),
    packet_sha256="7c0bf066203c8f73fabc9e12d288ea2d5229c27b7f08912f337379c947c4f6bc",
    steps=(
        Step(
            "divider_position",
            "B2",
            ("v2", "v3"),
            "Identify the actual off-center station of the divider from its mounted fastener pair.",
            AliasWitness(
                "The centered mount has a similar brass fastener, and the centered pull looks aligned with it.",
                "A centered split gives room for six cartons.",
                "The divider's square front head and larger rear washer match the offset overhead station.",
            ),
        ),
        Step(
            "pack",
            "Q",
            ("divider_position", "v1"),
            "Use the carton's width on each side of the divider independently and add the two maximum counts.",
        ),
    ),
    query_level=2,
    review_notes=(
        "The spare view shows the genuine round pair in the neighboring cabinet.",
        "Both an undivided calculation and a centered guess yield the wrong count.",
    ),
)
