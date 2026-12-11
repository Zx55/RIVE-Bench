"""Reviewed source-only derivation for reversible duct cassettes."""

from spatial_benchmark.dataset.authoring.difficulty import (
    AliasWitness,
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    packet_sha256="515b4b95dc3e573a555bdf8385c96daff01e9f40fb3f431c1858f7ee42b9b7cd",
    sources=(
        "The active intake strip and installed first cassette select the two candidate feeds.",
        "The shared keyed landing has its own visible blank and open bores.",
        "The two bridge core cutaways show different isolated routes and different locating keys.",
        "The underside of the installed bridge shows its protruding locating key.",
        "The outlet cassette shows four separately routed working conduits.",
    ),
    steps=(
        Step(
            "feeds",
            "I",
            ("v1",),
            "Follow the separated installed intake pipes from the teal sources.",
        ),
        Step(
            "usable",
            "J",
            ("feeds", "v2"),
            "Remove the flow at the capped registered intermediate passage.",
        ),
        Step(
            "bridge",
            "B2",
            ("v3", "v4"),
            "Match the installed locating key to its cutaway and register the working channel map.",
            alias=AliasWitness(
                "Either bridge core fits the same duct lanes.",
                "The live landing lane reaches a different outlet cassette lane.",
                "The exposed brass locating key identifies the installed core.",
            ),
        ),
        Step(
            "outlet_feeds",
            "J",
            ("usable", "bridge"),
            "Map each surviving live passage through the installed bridge.",
        ),
        Step(
            "outlets",
            "J",
            ("outlet_feeds", "v5"),
            "Follow the outlet cassette channels to their lettered terminals.",
        ),
        Step("verdict", "Q", ("outlets",), "Select the fed outlets."),
    ),
    query_level=4,
    interfaces=("intake cassette", "capped landing", "keyed bridge", "outlet cassette"),
    judgment=FinalJudgment(kind="feasibility"),
    source_positions=(1, 3, 4, 5, 6),
)
