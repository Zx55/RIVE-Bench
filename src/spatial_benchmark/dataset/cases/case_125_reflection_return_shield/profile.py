"""Evidence graph for two-leg continuous reflected visibility."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "Four colored endpoint intervals are projected onto the fixed eye rail.",
        "The green tag center and finite vertical silver face are registered in the common floor frame.",
        "The fixed foreground sleeve exposes both faces and lateral extent.",
        "The installed opaque shield is seated on one of two keyed mounts beyond the actual tag.",
    ),
    steps=(
        Step(
            "register",
            "B1",
            ("v1", "v2"),
            "Transfer the surveyed tag, mirror face, and physical eye rail into the shared floor frame.",
        ),
        Step(
            "virtual",
            "I",
            ("register",),
            "Reflect the real tag across the finite mirror's supporting plane to obtain the virtual target.",
        ),
        Step("sleeve", "B0", ("v3",), "Read the foreground sleeve's finite footprint."),
        Step(
            "shield",
            "B0",
            ("v4",),
            "Read the actual opaque footprint of the seated shield.",
        ),
        Step(
            "whole_walk",
            "Q",
            ("virtual", "sleeve", "shield", "v1"),
            "Check mirror extent and both finite physical legs for the entire motion.",
        ),
    ),
    packet_sha256="9a898b7cfae13987f158fa3b46bd29719004381e152ef548d5075dd8a50ee475",
    source_positions=(2, 3, 4, 5),
    query_level=3,
    interfaces=(
        "Eye rail to foreground sleeve",
        "Fore sleeve to mirror",
        "Mirror to the mounted green tag",
    ),
    judgment=FinalJudgment(
        "interior_events",
        "Check only the walk endpoints or only the incident virtual-image ray.",
        "C clears both endpoints and keeps its incident leg clear, but at y=6.12 the physical return leg crosses the seated shield.",
    ),
)
