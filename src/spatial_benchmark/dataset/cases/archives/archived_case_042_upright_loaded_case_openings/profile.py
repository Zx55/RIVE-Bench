"""The fitted case binding and two-face passage comparison."""

from spatial_benchmark.dataset.authoring.difficulty import (
    AliasWitness,
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "Two case profiles in the loading station, with one on the wheeled locking shoe and the other on fixed furniture.",
        "An empty four-opening wall with both sets of visible jambs and lintels.",
    ),
    steps=(
        Step(
            "fitted",
            "B2",
            ("v1",),
            "Bind the loaded carrier to the corresponding case envelope.",
            AliasWitness(
                "The spare is the same shell in the other orientation.",
                "The portrait orientation fits B where the landscape orientation fits A.",
                "Only one case rests in the wheel-mounted locking shoe.",
            ),
        ),
        Step(
            "fit",
            "Q",
            ("fitted", "v2"),
            "Compare the carried rectangular profile with both faces of each opening.",
        ),
    ),
    query_level=2,
    interfaces=("finite thickness opening wall",),
    topology="Each passage has a wider mouth and a centered rear liner. The carried shell may translate in position while its orientation stays fixed.",
    source_positions=(1, 3),
    judgment=FinalJudgment("feasibility"),
    packet_sha256="6d4e3844c6eb7d60143417a8c8dd24ade4440ebacefe3462c139050114f55ba6",
)
