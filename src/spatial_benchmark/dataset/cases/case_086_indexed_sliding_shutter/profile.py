"""Recover a displacement through two periodic aliases and a range constraint."""

from spatial_benchmark.dataset.authoring.difficulty import (
    AliasWitness,
    DifficultyProfile,
    Step,
)

PROFILE = DifficultyProfile(
    packet_sha256="c64c2956324353b021c9a76cdfa00f8cb893c5bea82d0efd3e050b57250974f1",
    sources=(
        "Orange station, observed repeat pitch, fixed datum and home witness.",
        "Turquoise station, different repeat pitch and the same relative home.",
        "Fixed lower and upper rail ends on the shared series of detents.",
        "The removed cover cutout indices in the home key frame.",
        "The four fixed holes in the stationary frame.",
    ),
    source_positions=(1, 2, 3, 5, 6),
    steps=(
        Step(
            "orange",
            "B2",
            ("v1", "v3"),
            "Read allowed displacements from the orange offset and repeated physical pitch.",
            AliasWitness(
                "Several detent shifts have the photographed orange phase.",
                "Using only that phase can move the cover too far left or right and change the usable probes.",
                "The turquoise phase and physical stops select a common shift.",
                nonlocal_resolution=True,
            ),
        ),
        Step(
            "teal",
            "B2",
            ("v2", "v3"),
            "Read allowed displacements from the teal offset and its independent repeated pitch.",
            AliasWitness(
                "Two in-range shifts can have the same turquoise phase.",
                "Substituting the other shift changes the claimed aperture alignment.",
                "The orange reader fixes which repeat is installed.",
                nonlocal_resolution=True,
            ),
        ),
        Step(
            "position",
            "J",
            ("orange", "teal", "v3"),
            "Intersect the two independent phase constraints with the physical travel range to recover the single hidden displacement.",
        ),
        Step(
            "cutouts",
            "I",
            ("position", "v4"),
            "Translate the home aperture locations by the inferred displacement.",
        ),
        Step(
            "probes",
            "Q",
            ("cutouts", "v5"),
            "Check which fixed probes align with an open aperture.",
        ),
    ),
    query_level=2,
    interfaces=("moving cover to stationary guide bank",),
)
