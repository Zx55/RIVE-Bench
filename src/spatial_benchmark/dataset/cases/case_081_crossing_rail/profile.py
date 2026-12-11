"""Structural evidence graph for the closest approach of the two carriers."""

from spatial_benchmark.dataset.authoring.difficulty import (
    AliasWitness,
    DifficultyProfile,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "The first overhead gives each cart's center and rail registration at the first recorded instant.",
        "The second overhead gives the same two center marks one second later on those same rails.",
        "The flooring plan shows the same two asymmetric paving inlays, both rails, and each colored panel boundary.",
    ),
    steps=(
        Step(
            "registered_frames",
            "B2",
            ("v1", "v2", "v3"),
            "Register the two wheeled carriers on their own fixed straight rails using the same paving grid.",
            AliasWitness(
                "A similar red trolley with a pale round marker appears in the final close photo.",
                "Treating it as a third rail position would change the red velocity and move the projected midpoint.",
                "The rail positions are the two timed originals. The spare trolley has swivel wheels and sits on paving away from the track.",
            ),
        ),
        Step(
            "velocities",
            "I",
            ("v1", "v2", "registered_frames"),
            "Use the one second changes in the two registered marks to recover the independent speeds.",
        ),
        Step(
            "closest_time",
            "I",
            ("velocities", "v2"),
            "Minimize the squared plan separation on the remaining finite rails.",
        ),
        Step(
            "panel",
            "Q",
            ("closest_time", "v3", "registered_frames"),
            "Place the midpoint at this time in the registered colored panel plan.",
        ),
    ),
    query_level=4,
    source_positions=(1, 2, 3),
    packet_sha256="d7cd16c289be448437e318a15257b16d20375f0a16e93478bb047007108e8cc9",
)
