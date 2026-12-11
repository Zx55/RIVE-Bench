"""Reviewed source-only derivation for the garden bridge path."""

from spatial_benchmark.dataset.authoring.difficulty import (
    AliasWitness,
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    packet_sha256="dc5648d899949a740a26fa42fcf1b38dff158c6af8f8fa097c5e92df58201ccb",
    sources=(
        "The ground survey shows the A–B–D connector, the C–W–A leg and the insert bay.",
        "The raised plan shows the D–U–V deck and the separate grade levels at the crossing.",
        "The round-key insert shows whether A and C are joined.",
    ),
    steps=(
        Step(
            "grade",
            "B2",
            ("v1", "v2"),
            "Match the D stair across levels while retaining the independent crossing paths.",
            alias=AliasWitness(
                alternative="Join the projected A–B and D–U paths at their crossing.",
                effect="This supplies a false alternate return path through B.",
                decisive_cue="The photographed crossing section shows separated grades, with a stair marked at D only.",
                nonlocal_resolution=True,
            ),
        ),
        Step(
            "graph",
            "J",
            ("grade", "v3"),
            "Recover the final graph by adding the seated indexed bridge.",
        ),
        Step(
            "verdict",
            "Q",
            ("graph",),
            "Check which nodes lie on cycles using the alternate connection between neighbors.",
        ),
    ),
    query_level=4,
    interfaces=("D stair", "level-separated overpass", "seated bridge insert"),
    judgment=FinalJudgment(kind="feasibility"),
    source_positions=(1, 2, 4),
)
