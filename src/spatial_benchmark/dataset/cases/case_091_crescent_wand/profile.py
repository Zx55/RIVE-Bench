"""Independent arc, radius and elevation evidence for the wand."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    packet_sha256="fcdddc43c4081656b6d033e3d783ca5e3949f1a119088b7d0e04219d7226d1a8",
    sources=(
        "The underside shows the shoe axis, bearing and unlike registration keys.",
        "The installed deck shows the start and endpoint of the wand's confined arc.",
        "The height survey shows the installed shoe base against both post caps.",
        "The bare deck shows the horizontal positions and height-family colors of the candidate heads.",
    ),
    steps=(
        Step(
            "reach",
            "B1",
            ("v1", "v2"),
            "Match the actual offset shoe's axis to the installed receiver and recover its orbit radius.",
        ),
        Step(
            "sector",
            "I",
            ("reach", "v2"),
            "Recover the quadrant allowed by the curved track.",
        ),
        Step(
            "overlaps",
            "J",
            ("sector", "v3", "v4"),
            "Resolve which plan overlap bands can also occur at the two observed height families.",
        ),
        Step(
            "query",
            "Q",
            ("overlaps",),
            "Check whether each complete post-head test has a contact during the allowed arc.",
        ),
    ),
    judgment=FinalJudgment(
        kind="swept_envelope",
        shortcut="Ignore the sweep radius or use only plan overlap.",
        witness="B lies in the swept radial band and at the contact height. C lies in the band and below the shoe.",
    ),
    query_level=4,
    interfaces=("mounting seat to floor chart",),
    source_positions=(2, 3, 4, 5),
)
