"""Evidence profile for the frozen courtyard shadow originals."""

from spatial_benchmark.dataset.authoring.difficulty import DifficultyProfile, Step

PROFILE = DifficultyProfile(
    sources=(
        "One-metre post, its head shadow, and the oriented paving grid.",
        "Ring-shaped shadow and attached wire shadow on the paving.",
        "Spare ring aligned with the height-check graduation.",
        "Numbered anchors, the drain and plates, and the longitudinal stripes.",
        "Screen footing, bronze double stripe, and shared paving geometry.",
    ),
    steps=(
        Step(
            "sun_offset", "I", ("v1",), "Recover signed shadow displacement per metre."
        ),
        Step(
            "ring_projection",
            "I",
            ("sun_offset", "v2", "v3"),
            "Reverse the calibrated shadow offset at the measured ring height.",
        ),
        Step(
            "anchor_frame",
            "B1",
            ("ring_projection", "v4", "v5"),
            "Transfer the projected ring through the screen and stripe datums into the far-side view.",
        ),
        Step(
            "drain_crossing",
            "Q",
            ("anchor_frame", "v4"),
            "Find the strings that cross both banks along the span of one plate.",
        ),
    ),
    query_level=2,
    interfaces=("Drain between the projected-ring side and the ground anchors",),
    packet_sha256="5df229c8ddc91f13bd71fc5ab9f8248682237c0038fae4c551e82e3a3c6a5afc",
)
