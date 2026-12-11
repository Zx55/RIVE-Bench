"""Profile of the photographed evidence and required geometric judgments."""

from spatial_benchmark.dataset.authoring.difficulty import (
    AliasWitness,
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    packet_sha256="48afd8ae472abd04f086a733818fec5ac7a044de1982a64660f227ba8505fd95",
    sources=(
        "Western amber ridge cap indexes the left endpoint in plan.",
        "Eastern view of matching ridge cap provides the other plan endpoint.",
        "The rained-upon roof shows marks A through D and its four eaves.",
        "The installed gold and silver pipe couplings identify which upper gutters feed the awning.",
        "The lower awning plan gives the installed drop points and teal trough position.",
        "Three support heights on one datum determine the plane's two signed downhill components.",
    ),
    steps=(
        Step(
            "roof",
            "B1",
            ("v1", "v2", "v3"),
            "Register both upper ridge caps and the four rain starts in one plan.",
        ),
        Step(
            "eaves",
            "I",
            ("roof",),
            "Find each mark's upper slope direction and first reachable eave.",
        ),
        Step(
            "transfer",
            "J",
            ("eaves", "v4", "v5"),
            "Map the two fitted eave gutters to their matching lower pipe drop positions.",
        ),
        Step(
            "crossfall",
            "B2",
            ("v5", "v6"),
            "Infer the installed planar awning grade from the shared corner heights.",
            alias=AliasWitness(
                "Either east support level fits the same receiving awning plan.",
                "Changing the crossfall changes which pipe drop reaches the teal trough.",
                "The common height profile shows the fitted east support below the origin.",
            ),
        ),
        Step(
            "verdict",
            "Q",
            ("transfer", "crossfall"),
            "Test whether each lower track hits the teal trough before another edge.",
        ),
    ),
    query_level=4,
    interfaces=(
        "paired upper ridge ends",
        "upper gutters to installed droppers",
        "lower plan to common support datum",
    ),
    source_positions=(1, 3, 4, 5, 6, 7),
    judgment=FinalJudgment(kind="feasibility"),
)
