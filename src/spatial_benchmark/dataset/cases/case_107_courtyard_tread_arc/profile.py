"""Profile of the photographed evidence and required geometric judgments."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    packet_sha256="ebd8b673f4a49a9838200c88f0da11eabde76433c58377ad3208a7a40734b801",
    sources=(
        "Visible blue centre-stripe fragments fixed to three ticks on the same lower turn.",
        "The mounted outside wheel shows both tread edges and the actual blue stripe applicator.",
        "Four labelled cap centres in the same tile coordinates.",
    ),
    steps=(
        Step(
            "hands",
            "B1",
            ("v1", "v2"),
            "Associate the blue chalk stripe with the actual outside wheel, excluding the garden-swing rail.",
        ),
        Step(
            "arc",
            "I",
            ("hands",),
            "Intersect the perpendicular bisectors of the three matched chalk positions to recover the turn centre and radius.",
        ),
        Step(
            "sweep",
            "J",
            ("arc", "v2"),
            "Expand the recovered arc by the measured tread radius on either side.",
        ),
        Step(
            "cap",
            "Q",
            ("sweep", "v3"),
            "Compare squared centre distances to the lower-half annulus.",
        ),
    ),
    judgment=FinalJudgment(
        kind="swept_envelope",
        shortcut="Test against the centerline or ignore the installed wheel's tread width.",
        witness="A and C lie in the actual tread band over the recovered half-arc.",
    ),
    query_level=4,
    interfaces=("three courtyard crops to a turn", "mounted wheel to its floor marks"),
    source_positions=(2, 3, 4),
)
