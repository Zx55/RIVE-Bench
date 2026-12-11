"""Score the reconstruction of the admissible elbow and full-link occupancy."""

from spatial_benchmark.dataset.authoring.difficulty import (
    AliasWitness,
    DifficultyProfile,
    Step,
)

PROFILE = DifficultyProfile(
    packet_sha256="8ae8229657a05d6423c544f2b988ba3bbc436008161554131f66809eca48b6b1",
    sources=(
        "The two retained links have equal, measurable center-to-center spans.",
        "The striped side and fixed axle give an allowed elbow half-plane.",
        "The socket panel gives four targets in the axle frame.",
        "The indexed under-shelf view fixes the occupied rectangle in that frame.",
    ),
    steps=(
        Step(
            "pivots",
            "B1",
            ("v1", "v3"),
            "Assign the complete retained bars to the socket axle.",
        ),
        Step(
            "elbows",
            "J",
            ("pivots", "v3"),
            "Solve the two equal-radius intersections for each plausible terminal socket.",
        ),
        Step(
            "guide",
            "B2",
            ("elbows", "v2"),
            "Choose an admissible elbow on the striped side.",
            AliasWitness(
                "B also has a lower elbow with both correct bar lengths.",
                "B's lower pose clears the shelf.",
                "The lower elbow lies behind the installed striped lip.",
            ),
        ),
        Step(
            "links",
            "I",
            ("guide",),
            "Recover both complete shaft spans from the retained pivots.",
        ),
        Step(
            "query",
            "Q",
            ("links", "v4"),
            "Check the union of the complete shafts against the registered shelf.",
        ),
    ),
    query_level=4,
    interfaces=("arm axle to guide", "arm axle to shelf"),
    source_positions=(1, 3, 4, 5),
)
