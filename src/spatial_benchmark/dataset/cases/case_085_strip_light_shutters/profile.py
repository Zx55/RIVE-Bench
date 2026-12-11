"""Recover the light strip, then test union coverage and an internal leak."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    Step,
)

PROFILE = DifficultyProfile(
    packet_sha256="fda8039de1abbcdd5767b0faedb9d50a0214b6c75b48d497e536a40c4b675e11",
    sources=(
        "The installed calibration vane edges, lamp housing, receiver and shared chart.",
        "Fully dark edges and partial shadow on the calibration receiver.",
        "The first operating shutter's actual blocked span.",
        "The second operating shutter's distinct position and blocked span.",
        "Locations of the four marker centers on the signed reference grid.",
    ),
    source_positions=(1, 3, 4, 5, 6),
    steps=(
        Step(
            "register",
            "B1",
            ("v1", "v2"),
            "Orient the receiver chart with the brass and blue ends and the fixed vane's indicated longitudinal station.",
        ),
        Step(
            "source",
            "I",
            ("register", "v1", "v2"),
            "Recover the strip's two emitting endpoints from corresponding umbra edges.",
        ),
        Step(
            "blocked1",
            "I",
            ("source", "v3", "v5"),
            "Project the first installed blocker's span to the light strip for each target.",
        ),
        Step(
            "blocked2",
            "I",
            ("source", "v4", "v5"),
            "Project the second blocker's span from its distinct longitudinal plane.",
        ),
        Step(
            "union",
            "Q",
            ("blocked1", "blocked2", "source"),
            "Check whether the continuous union covers the entire source and eliminates internal gaps.",
        ),
    ),
    query_level=4,
    interfaces=(
        "emitter past calibration vane to receiver",
        "target path past first shutter",
        "target path past second shutter",
    ),
)
