"""Three measured silhouette supports constrain keyed fourth-direction fits."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    Step,
)

PROFILE = DifficultyProfile(
    packet_sha256="e5071bb6ecb26a91f12cf9c1a2f98248c148ac90039353396f3d9dd570045b72",
    sources=(
        "The blue, rust and teal survey stations face across measured signed directions.",
        "The drum's complete blue silhouette relative to its width ruler.",
        "The drum's complete rust silhouette against the same reference unit.",
        "The independent teal diagonal support reading.",
        "The clear dimensions of four detached frames in their local axes.",
        "The installed directions of the four matching key mounts.",
    ),
    source_positions=(1, 2, 3, 4, 5, 7),
    steps=(
        Step(
            "stations",
            "B0",
            ("v1", "v2", "v3", "v4"),
            "Bind the three physical silhouette surveys to the matching width direction colors.",
        ),
        Step(
            "support",
            "J",
            ("stations", "v2", "v3", "v4"),
            "Recover the hidden elliptical support from independent horizontal, vertical and +45-degree measurements.",
        ),
        Step(
            "frames",
            "B1",
            ("v5", "v6"),
            "Bind the measured dimensions to keyed frames and retain the 45-degree orientation signs.",
        ),
        Step(
            "fits",
            "Q",
            ("support", "frames"),
            "Require strict clearance in both actual axes of each keyed opening.",
        ),
    ),
    query_level=3,
    interfaces=("drum to keyed test opening",),
)
