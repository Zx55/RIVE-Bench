"""Private reviewed source dependencies for the shrink-print item."""

from spatial_benchmark.dataset.authoring.difficulty import DifficultyProfile, Step

PROFILE = DifficultyProfile(
    sources=(
        "Single blue material direction, before and after gauge, and millimetre rules.",
        "Double red material direction, before and after gauge, and millimetre rules.",
        "Circular printed inks, asymmetric film face, and the signed registration cross.",
        "A and B inlay rectangles in a calibrated flat tray with the matching cross.",
        "C and D inlay rectangles in a separately calibrated flat tray with the matching cross.",
    ),
    steps=(
        Step(
            "gauge_axes",
            "B1",
            ("v1", "v2", "v3"),
            "Match the single and double gauge marks to the two signed directions on the film.",
        ),
        Step(
            "axis_factors",
            "I",
            ("gauge_axes",),
            "Compute the separate heated-to-unheated length ratios along the signed axes.",
        ),
        Step(
            "mapped_inks",
            "I",
            ("axis_factors", "v3"),
            "Transform both the center and the full circular boundary of each printed spot.",
        ),
        Step(
            "plate_register",
            "B1",
            ("v3", "v4", "v5"),
            "Match the signed printed and tray crosses to orient each flat inlay outline.",
        ),
        Step(
            "fits",
            "Q",
            ("mapped_inks", "plate_register"),
            "Check full-ellipse containment against the finite sides of each matching panel.",
        ),
    ),
    query_level=2,
    packet_sha256="f31f879dfa7a14db8119d9c0bc2cd0499cc01e6531a2adb374b3b6ca1003c0e8",
    source_positions=(1, 2, 3, 4, 5),
)
