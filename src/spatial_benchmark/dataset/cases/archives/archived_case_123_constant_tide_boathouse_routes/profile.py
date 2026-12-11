"""Private structural profile from the sufficient native originals."""

from spatial_benchmark.dataset.authoring.difficulty import (
    AliasWitness,
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    packet_sha256="b1349c3eb95f58033b0d307663242649e92e517213fd26667a1756b88b170cf3",
    sources=(
        "Existing tide rail lower/upper stops and float centreline on the pictured boat.",
        "Fitted canopy profile and calibrated loaded boat waterline; both the keel and top are visible in a dry-lift view.",
        "The actual raised sleeper sills below the four routes, missing from the high-beam picture.",
        "The four later bridge beams with fixed rail alignment to those same routes.",
    ),
    steps=(
        Step(
            "rig",
            "B2",
            ("v2",),
            "Use the loaded draft and the canopy genuinely bolted to the pictured boat.",
            AliasWitness(
                "Another rig can be fitted to that hull.",
                "A higher rig leaves only A feasible.",
                "The complete loaded shoulder, stanchions and canopy appear in one source.",
            ),
        ),
        Step(
            "cuts",
            "B1",
            ("v3", "v4"),
            "Register the floor sleeper and the overhead beam of each actual channel.",
        ),
        Step(
            "query",
            "Q",
            ("v1", "rig", "cuts"),
            "Intersect the allowable tide range with the strict hull and canopy clearance windows per route.",
        ),
    ),
    query_level=3,
    source_positions=(1, 2, 3, 5),
    interfaces=("transverse bed cut", "later overhead beam cut"),
    topology="Fixed hull attitude and installed height. Each route crosses a finite floor sill and later passes below a finite overhead beam; side clearance is generous. All intervening surfaces lie outside the active bottlenecks. One route can choose any level in the marked range but cannot change level mid-route.",
    judgment=FinalJudgment(
        "interior_events",
        "Check the sill at high tide and overhead beam at low tide independently for each route.",
        "Shortcut gives ABCD while the verified key is ACD.",
    ),
)
