"""Image graph for two independent optical loci and two separate apertures."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "Calm-water reflection establishes an independent scene-registered ray.",
        "Detached pendant silhouette and a known calibration post both cast original-image shadows.",
        "Close near screen aperture shows full horizontal and vertical limits.",
        "Close far screen aperture exposes two distinct heights and both outlines.",
        "Plan ties both hanging screens to the candidate eye positions without exposing the pendant.",
    ),
    steps=(
        Step(
            "water",
            "I",
            ("v1",),
            "Use the reflected sightline and horizontal water as one height–depth relation.",
        ),
        Step(
            "sun",
            "I",
            ("v2",),
            "Use the reference post to calibrate signed sun slope and form an independent relation.",
        ),
        Step(
            "find",
            "J",
            ("water", "sun"),
            "Intersect both loci to recover the hidden pendant’s height and depth.",
        ),
        Step(
            "near",
            "I",
            ("find", "v3", "v5"),
            "Compute each eye ray's finite near-opening intercepts.",
        ),
        Step(
            "far",
            "I",
            ("find", "v4", "v5"),
            "Check the same eye ray against the two different far openings.",
        ),
        Step(
            "judge",
            "Q",
            ("near", "far"),
            "Require uninterrupted passage through both masks.",
        ),
    ),
    query_level=2,
    source_positions=(1, 2, 3, 5, 6),
    packet_sha256="c2c2995fca43ee7adea7964ae7887910ea2b9cf87233d4b095ce30af41aa6f84",
    interfaces=(
        "Pool to near screen",
        "Near screen to far screen",
        "Far screen to pendant bay",
    ),
    judgment=FinalJudgment("feasibility", query_steps=("near", "far")),
)
