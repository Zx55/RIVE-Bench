"""Structural profile of two signed measures and the marked approach."""

from spatial_benchmark.dataset.authoring.difficulty import (
    AliasWitness,
    DifficultyProfile,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "The south elevation shows each colored panel's brass and pale ends and both bands of the corner post.",
        "The west elevation has the same end caps on a reversed side axis and the same banded post.",
        "The overhead shows the two axis reference pairs and the viewing ring's diagonal stripe while the opaque roof conceals the panels.",
    ),
    steps=(
        Step(
            "registered_axes",
            "B1",
            ("v1", "v2", "v3"),
            "Use the matching two bands and corner fittings to measure both signed axes in a common frame.",
        ),
        Step(
            "signed_spans",
            "B2",
            ("v1", "v2", "registered_axes"),
            "Pair each colored panel's signed end-to-end spans by its brass and pale ends.",
            AliasWitness(
                "The broad red close-up looks like a direct clue to the greatest width.",
                "Using the panel's unprojected size would select red.",
                "The two registered end displacements and the overhead stripe show that the approach is nearly along red's long direction.",
            ),
        ),
        Step(
            "transverse_axis",
            "I",
            ("v3", "registered_axes"),
            "Read the direction perpendicular to the marked diagonal.",
        ),
        Step(
            "width",
            "Q",
            ("signed_spans", "transverse_axis"),
            "Compare finite widths along that diagonal's transverse axis.",
        ),
    ),
    query_level=3,
    review_notes=(
        "All four silhouettes include round end stiles of the same nominal diameter.",
    ),
    source_positions=(1, 2, 4),
    packet_sha256="2802f7cdbf1e234d28894690329c2a9650df6b0b61fd34481eb3958cfc4860a0",
)
