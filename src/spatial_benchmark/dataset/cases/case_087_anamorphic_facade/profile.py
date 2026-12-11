"""Position-dependent alignment across two separate transparent panels."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    Step,
)

PROFILE = DifficultyProfile(
    packet_sha256="389d2c9deb7469882d65ef8b4eb90233641f5242d578a6f17132e01ff3ca41d6",
    sources=(
        "Depth offsets of both installed transparent carrier brackets.",
        "The teal bracket's end marker on its own signed panel edge.",
        "The rust bracket's endpoint marker in the matching height chart.",
        "Four marked station positions at the rail.",
    ),
    source_positions=(1, 2, 3, 4),
    steps=(
        Step(
            "panels",
            "B1",
            ("v1", "v2", "v3"),
            "Match color-coded panel depths and carry the signed screen coordinate from both face surveys into the shared floor frame.",
        ),
        Step(
            "angles",
            "I",
            ("panels", "v4"),
            "Transfer both marked stripe ends into each viewing station to obtain its two bearings.",
        ),
        Step(
            "gap",
            "Q",
            ("angles",),
            "Select the station with the smallest angular separation between the marked ends.",
        ),
    ),
    query_level=2,
    interfaces=(
        "eye rail to near transparent panel",
        "near panel to far transparent panel",
    ),
)
