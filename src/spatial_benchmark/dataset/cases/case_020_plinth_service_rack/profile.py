"""Evidence profile for the frozen plinth service rack originals."""

from spatial_benchmark.dataset.authoring.difficulty import DifficultyProfile, Step

PROFILE = DifficultyProfile(
    sources=(
        "Tray, upper seated pad, clear gap at the other pad, and Roman pedestal marks.",
        "Matching pedestal marks, lower seated pads and gaps, and the shoe symbols.",
        "Symbol-marked inspection plates with open sockets, locators, and direction arrows.",
        "Detached gauges with labeled pin centers, locators, and arrows.",
    ),
    steps=(
        Step(
            "upper_contact", "I", ("v1",), "Identify the pedestal supporting the tray."
        ),
        Step(
            "pedestal",
            "B0",
            ("upper_contact", "v2"),
            "Match the selected pedestal to the lower view by its Roman numeral.",
        ),
        Step(
            "shoe",
            "I",
            ("pedestal", "v2"),
            "Follow the seated lower pad to the circle-marked shoe.",
        ),
        Step(
            "inspection_plate",
            "B0",
            ("shoe", "v3"),
            "Select the matching circle-marked forward plate.",
        ),
        Step(
            "gauge_frames",
            "B1",
            ("inspection_plate", "v3", "v4"),
            "Resolve orientation about the two square locators with the arrows.",
        ),
        Step(
            "pin_fit",
            "Q",
            ("gauge_frames", "v3", "v4"),
            "Test simultaneous insertion of two pins into separate sockets.",
        ),
    ),
    query_level=2,
    packet_sha256="b84faa5b58a4744be59d5d4ce1028f8ec242fe7e1979b9c026d71fae796027ea",
)
