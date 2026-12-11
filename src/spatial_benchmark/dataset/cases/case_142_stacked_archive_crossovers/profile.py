"""Evidence dependencies of two-source directed reachability on stacked walkways."""

from spatial_benchmark.dataset.authoring.difficulty import (
    AliasWitness,
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "South entry branches and A/C bays, including the stacked connector approach.",
        "North entry branches and B/D bays on distinct levels.",
        "Crossing deck survey showing arrows pointing toward the far landings.",
        "South side elevation exposing which stacked sill meets the upper staircase.",
        "East side elevation exposing which stacked sill meets the lower staircase.",
    ),
    steps=(
        Step(
            "south_paths",
            "B1",
            ("v1",),
            "Attach A and C to their actual south-side paths from entry S.",
        ),
        Step(
            "north_paths",
            "B1",
            ("v2",),
            "Attach B and D to actual north-side paths from entry T.",
        ),
        Step(
            "south_join",
            "B2",
            ("v1", "v3", "v4"),
            "Match the vertical landing of the blue bridge to the south-side paths.",
            AliasWitness(
                "In a square-on plan the blue bridge can reach the upper entry shelf.",
                "T could then reach A, giving A, B and C.",
                "The side photograph shows the actual step lip reaching the lower H sill.",
                True,
            ),
        ),
        Step(
            "east_join",
            "B2",
            ("v2", "v3", "v5"),
            "Match the vertical landing of the tan bridge to the north-side bays.",
            AliasWitness(
                "In a square-on plan the brown branch can reach D above B.",
                "The common reachable set becomes C and D.",
                "The side photograph shows which stacked bay platform is physically joined.",
                True,
            ),
        ),
        Step(
            "directed_graph",
            "J",
            ("south_paths", "north_paths", "south_join", "east_join"),
            "Compose the local directed paths with the two actual one-way links.",
        ),
        Step(
            "common_reachable",
            "Q",
            ("directed_graph",),
            "Compute reachability from both entries and intersect the reachable bays.",
        ),
    ),
    judgment=FinalJudgment("feasibility"),
    query_level=4,
    interfaces=("south fork", "north fork", "stacked south sill", "stacked bay sill"),
    packet_sha256="67395e9a90e4157cb63dd8eaeebc926f31fc55148504a5588cec092f3ed16f29",
    source_positions=(1, 3, 4, 5, 6),
)
