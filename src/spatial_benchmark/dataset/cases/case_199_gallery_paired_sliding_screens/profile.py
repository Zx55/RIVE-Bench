"""Private structural profile from the sufficient native originals."""

from spatial_benchmark.dataset.authoring.difficulty import (
    AliasWitness,
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    packet_sha256="c3717690e6d24a6e6dcbe367fa03cc4f0aa3cb3bdb2b2671bff992e486070d2a",
    sources=(
        "Gallery floor plan and all eight portals, showing two independent paths per room and no inter-room bypass.",
        "Second shutter rail and its plate/portal positions.",
        "First shutter rail. Widths of installed plates and their registration against four openings.",
        "Installed straight or crossed link and equal travel between mechanical endpoints.",
    ),
    steps=(
        Step(
            "phase",
            "B2",
            ("v4",),
            "Recover the motion sign of the installed second shaft.",
            AliasWitness(
                "An opposed belt run fits the same paired drums.",
                "Opposed coupling gives CD.",
                "The single installed working loop visibly follows the uncrossed route.",
            ),
        ),
        Step(
            "closure",
            "J",
            ("v2", "v3", "phase"),
            "Pair each measured blade coverage interval with the same travel coordinate on the other row.",
        ),
        Step(
            "query",
            "Q",
            ("v1", "closure"),
            "Find rooms whose two distinct routes never both close during full travel.",
        ),
    ),
    query_level=3,
    source_positions=(1, 3, 4, 5),
    interfaces=("first gallery shutter wall", "second gallery shutter wall"),
    topology="The task checks the graph at each frozen instant, with zero transit-time restriction. The routes can differ between positions. A threshold is blocked when its shutter leaves no positive-width opening. The two rows of physical blades are driven by one keyed transmission at equal rate.",
    judgment=FinalJudgment(
        "interior_events",
        "Check access only at the shared start and end stops.",
        "Shortcut gives ABCD while the verified key is AC.",
    ),
)
