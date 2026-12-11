"""Minimal evidence dependency for the released packet."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "Near mask / cropped low and high calibration edge exposures",
        "Far mask / cropped low and high calibration edge exposures",
        "Marked target strip on receiver at X=12",
        "Test lamp stations in the registered plane at X=0",
    ),
    steps=(
        Step(
            "near",
            "I",
            ("v1",),
            "Recover both near-mask endpoints from the two clipped shadow edges.",
        ),
        Step("far", "I", ("v2",), "Independently recover both far-mask endpoints."),
        Step(
            "test",
            "J",
            ("near", "far", "v4"),
            "Project the two recovered masks for each lamp.",
        ),
        Step(
            "intersect",
            "J",
            ("test", "v3"),
            "Intersect their projected shadows on the judged strip.",
        ),
        Step(
            "verdict",
            "Q",
            ("intersect",),
            "Check same-position darkness over more than half the strip.",
        ),
    ),
    query_level=4,
    interfaces=("near mask", "far mask", "receiver strip"),
    packet_sha256="a56d74e244653a88c64487ecca80ddc8fe1a7311ec616dd508695f91d64f46a6",
    source_positions=(2, 3, 4, 5),
    judgment=FinalJudgment(
        "feasibility",
        shortcut="Compare only the near mask",
        witness="Compare only the near mask: ABC; Compare only the far mask: CD",
    ),
)
