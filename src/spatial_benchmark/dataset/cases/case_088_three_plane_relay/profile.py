"""Three serial signed mirror changes and independent finite support constraints."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    Step,
)

PROFILE = DifficultyProfile(
    packet_sha256="dc675e14f61b311c94aba1e3968350489de7620897d2a819ae58e79f1c7d7033",
    sources=(
        "Four actual launch positions in the YZ frame and the +X launch direction.",
        "Mirror I's diagonal and installed XY frame.",
        "Mirror II's signed YZ face and the crossbar marking its other extent.",
        "The finite X extent of mirror II's physical reflective portion.",
        "Mirror III's installed signed XZ face.",
        "The complete final exit boundary and signed photo axes.",
        "The installed exit plane's X position in the signed side survey.",
    ),
    source_positions=(1, 3, 4, 5, 6, 7, 8),
    steps=(
        Step(
            "charts",
            "B1",
            ("v1", "v2", "v3", "v4", "v5", "v6"),
            "Use the shared signed Cartesian grid to keep each separately surveyed plane oriented and bind the two faces visibly marked II.",
        ),
        Step(
            "first",
            "I",
            ("charts", "v1", "v2"),
            "Carry each beam to the first collision and change its direction from +X to +Y.",
        ),
        Step(
            "second",
            "I",
            ("first", "v3", "v4"),
            "Reject off-face hits against the finite coated X span and reflect survivors toward +Z.",
        ),
        Step(
            "third",
            "I",
            ("second", "v5"),
            "Apply the third signed coordinate transfer before the turn toward negative X.",
        ),
        Step(
            "opening",
            "Q",
            ("third", "v6", "v7"),
            "Check the two transverse bounds and whether the exit lies ahead of each outgoing ray.",
        ),
    ),
    query_level=3,
    interfaces=(
        "first mirror turn",
        "second mirror turn",
        "third mirror turn",
        "receiver exit",
    ),
)
