"""Review graph for registered parallax and stripe occlusion."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "First eye socket view: each badge center registered against the transverse pane ruler.",
        "Side crop: two installed rail depths identified by their matching badge colors.",
        "Second eye socket and finite stripe edges registered in a compact near-aisle survey.",
    ),
    steps=(
        Step(
            "rays",
            "I",
            ("v1", "v2"),
            "Recover real lateral target coordinates from the first rays and badge depths.",
        ),
        Step(
            "occlusion",
            "Q",
            ("rays", "v3"),
            "Trace the second-eye ray to each center through the stripe body.",
        ),
    ),
    query_level=1,
    source_positions=(1, 3, 4),
    packet_sha256="5d27f6aa2517a8c7b35737113c7e9c389437d3538f418878c236cdba5daab6be",
    judgment=FinalJudgment("local"),
)
