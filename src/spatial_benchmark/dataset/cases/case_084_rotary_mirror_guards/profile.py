"""Known home bearing, signed mirror rotation and staged ray passage."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "The single fixed mirror pivot and the reflected spot at its home mark.",
        "The same keyed hinge front and the four radial detent marks.",
        "The installed turquoise guard's two open spans.",
        "The installed red guard's two open spans at a distinct downstream station.",
    ),
    source_positions=(1, 2, 4, 5),
    packet_sha256="46ad31252e624cdf3ce4cfb306c4679211f715e0e19393d65b438ccd12403392",
    steps=(
        Step(
            "axis",
            "B1",
            ("v1", "v2"),
            "Tie the home mark to the shared hinge and distinguish clockwise from counterclockwise detents in the registered front view.",
        ),
        Step(
            "ray",
            "I",
            ("v1", "axis", "v2"),
            "Apply twice each signed mirror rotation to the observed home ray.",
        ),
        Step(
            "near",
            "I",
            ("ray", "v3"),
            "Compare projected rays with the nearer guard's two openings.",
        ),
        Step(
            "far",
            "Q",
            ("ray", "near", "v4"),
            "Check that every surviving ray also passes its actual rear guard opening.",
        ),
    ),
    query_level=2,
    interfaces=("mirror hinge to near guard", "near guard to far guard"),
)
