"""Structural profile for the five-view exposed-surface path."""

from spatial_benchmark.dataset.authoring.difficulty import (
    AliasWitness,
    DifficultyProfile,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "Blue stud, course grid and square repair on the front left corner.",
        "Rear red stud, width, and round repair at the opposite screen edge.",
        "The linked repairs, entire depth and full height of the short stone end.",
        "Lower pair of inlays in the blue facade's ruler and grid.",
        "Higher pair of inlays in the same blue facade chart.",
    ),
    steps=(
        Step(
            "facade_sense",
            "B2",
            ("v1", "v2", "v3"),
            "Bind the rear center to the front facade’s shared left-right sense.",
            AliasWitness(
                "The red facade ruler increases toward the opposite screen edge.",
                "Copying its screen direction makes only A cross even along the crest route.",
                "The square and round repairs are tied at the same physical end in the short-side image.",
            ),
        ),
        Step(
            "registered_endpoints",
            "I",
            ("facade_sense", "v1", "v2"),
            "Locate both studs in one cube-face chart.",
        ),
        Step(
            "shortest_development",
            "I",
            ("registered_endpoints", "v3"),
            "Use the full depth and top to rank nonrepeat face developments and recover the first segment.",
        ),
        Step(
            "inlay_chart",
            "B1",
            ("v1", "v4", "v5"),
            "Register the two inlay surveys to the front chart through their common physical height ruler and vertical joints.",
        ),
        Step(
            "cross_marked_interiors",
            "Q",
            ("shortest_development", "inlay_chart"),
            "Evaluate positive interior crossings of the uniquely shortest surface tape run.",
        ),
    ),
    query_level=3,
    interfaces=(
        "far facade to the keyed short end",
        "front face to the top of the pier",
    ),
    source_positions=(1, 2, 3, 4, 5),
    packet_sha256="258fb470ba27efd635d3c06ae7ef332d822c18933bd95043822c179634f9a14d",
)
