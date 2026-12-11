"""Evidence profile for the frozen two-mirror inspection originals."""

from spatial_benchmark.dataset.authoring.difficulty import DifficultyProfile, Step

PROFILE = DifficultyProfile(
    sources=(
        "Nested Brass and Blue mirror openings and the red disk relative to the hood notches.",
        "Signed hood guide and occupied Brass shoe in the paving chart.",
        "Occupied Blue shoe and its line in the same paving chart.",
        "Overhead support seam above the hidden disk.",
        "South mount centers and apertures in the low screen.",
        "North mount centers and apertures in the other low screen.",
    ),
    steps=(
        Step(
            "hood_bearing",
            "B1",
            ("v1", "v2"),
            "Bind the image direction and reflection order to the physical guide.",
        ),
        Step(
            "brass_return",
            "I",
            ("hood_bearing", "v2"),
            "Reflect the hood bearing at the occupied Brass plane.",
        ),
        Step(
            "blue_return",
            "I",
            ("brass_return", "v3"),
            "Reflect the first returned ray at the occupied Blue plane.",
        ),
        Step(
            "disk_center",
            "J",
            ("blue_return", "v4"),
            "Intersect the twice-reflected bearing with the support seam.",
        ),
        Step(
            "screen_charts",
            "B0",
            ("v4", "v5", "v6"),
            "Use the common numbered grid to register the target and both aperture surveys.",
        ),
        Step(
            "mount_visibility",
            "Q",
            ("disk_center", "screen_charts"),
            "Check that each mount's ray stays in a common opening across both screen faces.",
        ),
    ),
    query_level=2,
    interfaces=(
        "South mount area to peg through its screen",
        "North mount area to peg through its screen",
    ),
    packet_sha256="dbe7b05ddf25184c2d5e995bc247e4dae1aa2c49dd5982dc246a11525f259e1c",
)
