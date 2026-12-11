"""Private evidence profile for the reviewed packet."""

from spatial_benchmark.dataset.authoring.difficulty import (
    AliasWitness,
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    packet_sha256="99bfb917f4575ff856456f0de599802f286d662fbafc67aeb2c04843e1f75cab",
    sources=(
        "Overhead ground studio. Two distinct shared shafts and four mats.",
        "Upper gallery plan facing the other way. Both shared shafts and the hatch appear.",
    ),
    steps=(
        Step(
            "state",
            "B2",
            ("v1", "v2"),
            "Match shared shafts into the ground frame",
            AliasWitness(
                "Register the symmetric floor envelopes with no relative turn.",
                "The hatch projects over C in that registered frame.",
                "The distinct rectangular chimney and round vent exchange screen sides.",
            ),
        ),
        Step(
            "query", "Q", ("state",), "Place hatch projection in a marked mat footprint"
        ),
    ),
    query_level=1,
    source_positions=(1, 3),
    topology="The source photos independently expose upper and ground floors. The alternation moves the round hatch across the upper gallery without altering the shafts.",
    judgment=FinalJudgment("local"),
)
