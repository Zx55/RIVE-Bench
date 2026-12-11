"""Reviewed evidence dependencies of the market shelter."""

from spatial_benchmark.dataset.authoring.difficulty import DifficultyProfile, Step


PROFILE = DifficultyProfile(
    sources=(
        "A level elevation shows both roof undersides, the indexed eaves and shared knee rail.",
        "A stance from the aisle compares all four upright rack heights to the slab and fixed knee rail.",
        "The floor photograph places each color-matched top extent between the permanently indexed eaves.",
    ),
    steps=(
        Step(
            "axes",
            "B1",
            ("v1", "v2", "v3"),
            "Bind the continuous roof section, floor outlines and rack heights to the shared rail and eave-post marks.",
        ),
        Step(
            "roof",
            "I",
            ("axes",),
            "Read both undersides in the same elevation and recover the lower clearance at each rack edge.",
        ),
        Step(
            "clearance",
            "Q",
            ("roof", "v2", "v3"),
            "Test whether each entire rack top clears both slopes over its marked footprint.",
        ),
    ),
    query_level=2,
    source_positions=(1, 3, 4),
    packet_sha256="ebe8abb54d87e43979f7224ff7fc2e3cef2e25153ec990180c64e61a43d67413",
    review_notes=(
        "The centered façade is a separate decorative surface in front of the real ridge.",
        "The blue rack passes a center-height comparison but fails at its right edge.",
        "The level elevation removes the need to estimate an upward view's pitch or the rail's depth offset.",
    ),
)
