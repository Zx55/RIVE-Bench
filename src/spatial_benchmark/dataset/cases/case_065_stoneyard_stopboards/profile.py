"""Private sufficient-view reasoning graph for the constant-head intervention."""

from spatial_benchmark.dataset.authoring.difficulty import (
    AliasWitness,
    DifficultyProfile,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "Selected feed elbow joins one of two fixed intakes while the other is capped.",
        "Western shared wall, two boardways and the independent west bypass sill.",
        "Eastern boardways, protected floor and the common gallery lip on its staff.",
        "Actual reservoir surface against the fixed elevation datum.",
        "Visible continuous gallery cassette and a seated unused outlet plug.",
    ),
    steps=(
        Step(
            "source_bay",
            "B2",
            ("v1", "v2"),
            "Bind the active intake to the actual starting basin.",
            AliasWitness(
                "The same feeder can supply the blue bay directly.",
                "Direct feeding admits A alongside D.",
                "The copper return elbow seats over the western inlet in the original.",
            ),
        ),
        Step(
            "seat",
            "B2",
            ("v3", "v5"),
            "Register the physical crossover's two ends to the basin side of the wall.",
            AliasWitness(
                "The unused side has a second compatible cassette seat.",
                "Connecting the other pair makes C succeed instead of D.",
                "The connected channel runs continuously to the green-trimmed K port.",
            ),
        ),
        Step(
            "open_routes",
            "J",
            ("v2", "v3", "v4", "seat"),
            "Compare the true sills with the head, identifying the reachable western and eastern passages.",
        ),
        Step(
            "blocked_reachability",
            "J",
            ("source_bay", "open_routes"),
            "Find each test's reachable region after individually sealing its throat.",
        ),
        Step(
            "selected_closure",
            "Q",
            ("blocked_reachability",),
            "Require a fed blue bay and a dry test floor together.",
        ),
    ),
    query_level=3,
    interfaces=(
        "feed intake to western basins",
        "head gauges to all local rims",
        "east basin mouths to rear crossover",
    ),
    topology="parallel upper and lower spill routes",
    source_positions=(1, 2, 3, 4, 5),
    packet_sha256="baafac18aa6821356a1f840c3864e4e7e3fff8aefe63d492c86d4814d8c0a577",
)
