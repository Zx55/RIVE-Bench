"""Evidence profile for the frozen rain-garden spillway originals."""

from spatial_benchmark.dataset.authoring.difficulty import DifficultyProfile, Step

PROFILE = DifficultyProfile(
    sources=(
        "Orange-axis apron edge heights and the horizontal reference rail.",
        "Blue-axis apron edge heights and the perpendicular horizontal rail.",
        "Brass start disk and matching colored inlays in the first overhead chart.",
        "Rotated overhead chart, curb openings, and matching inlays.",
    ),
    steps=(
        Step(
            "orange_fall",
            "I",
            ("v1",),
            "Recover the signed fall per unit along the orange axis.",
        ),
        Step(
            "blue_fall",
            "I",
            ("v2",),
            "Recover the independent signed fall per unit along the blue axis.",
        ),
        Step(
            "steepest_descent",
            "I",
            ("orange_fall", "blue_fall"),
            "Form the downhill direction from the separately recovered gradient components.",
        ),
        Step(
            "apron_chart",
            "B1",
            ("v3", "v4"),
            "Rotate the start disk into the opening chart using the four inlays.",
        ),
        Step(
            "first_exit",
            "Q",
            ("steepest_descent", "apron_chart"),
            "Trace to the first apron boundary and test the opening interior there.",
        ),
    ),
    query_level=2,
    review_notes=(
        "Using just the larger blue component would send the line through D.",
    ),
    packet_sha256="756ee7f34e5359cc22a7539dde25e33c0e8af301fa22bd55c22910481fc2918c",
)
