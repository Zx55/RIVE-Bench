"""Private structural profile from the sufficient native originals."""

from spatial_benchmark.dataset.authoring.difficulty import (
    AliasWitness,
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    packet_sha256="c57bbb5b16bf2d91ec0ed85cbe96d3ea3bcfab38337b0f11f2fe9331a2b484d4",
    sources=(
        "Broad side photo shows low and high horizontal cord branches and all ring radial profiles.",
        "Clipped marker/installed keeper detail at the near return establishes the cord channel along the entire loop.",
        "Top registration photo shows the two credible parallel cord channels and ring center offsets.",
        "Opposite corner photo exposes the actual far return joining the same lower and upper runs into a rectangle.",
    ),
    steps=(
        Step(
            "track",
            "B2",
            ("v2",),
            "Bind the installed blue cord to one of the two support depths.",
            AliasWitness(
                "Parallel tracks accommodate the same closed loop.",
                "The other keeper depth gives C.",
                "The filmed keeper actually wraps the blue near return on one track.",
            ),
        ),
        Step(
            "crossings",
            "J",
            ("track", "v1", "v3", "v4"),
            "Register both branches of the same closed cord with distinct hoop disk planes in depth and height.",
        ),
        Step(
            "query",
            "Q",
            ("crossings",),
            "Test the signed crossing count and the feasible separating translations per independent pair.",
        ),
    ),
    query_level=3,
    source_positions=(1, 3, 4, 5),
    interfaces=("perpendicular hoop disk", "closed return at the far end"),
    topology="The closed cord is a simple planar rectangle without a knot or additional branch. Circular rings are orthogonal to it and judged independently of other rings or mounts. A disk crossing is strictly interior or exterior with margin. The planar-turnaround form provides constructive disjoint motion for unlinked pairs.",
    judgment=FinalJudgment(
        "interior_events",
        "Read the side silhouette alone, setting the depth offset between cord and ring centers to zero.",
        "Shortcut gives ACD while the verified key is AD.",
    ),
)
