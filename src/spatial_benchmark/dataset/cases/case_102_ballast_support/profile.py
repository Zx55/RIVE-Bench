"""Structural profile of the weighted transfer's complete polygonal path."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    packet_sha256="dfcb6e88fbdf9d93d6ed0f5d0651506d3ba15d72505d12f9cff22018ea15e05c",
    sources=(
        "The top deck gives each solid footprint and the fixed locations.",
        "The separate matching elevations yield the block heights.",
        "The first candidate chart gives two different convex support regions.",
        "The second registered candidate chart supplies the other two footprints.",
        "The numbered bends reveal the full translated path of the orange load.",
    ),
    steps=(
        Step(
            "registration",
            "B0",
            ("v1", "v2", "v5"),
            "Match each block footprint to its coded height and locate the moving block's guide in the deck frame.",
        ),
        Step(
            "trajectory",
            "I",
            ("registration",),
            "Use proportional block volumes and the ordered guide vertices to derive the weighted center-of-mass path.",
        ),
        Step(
            "verdict",
            "Q",
            ("trajectory", "v3", "v4"),
            "Check containment of every path segment in each convex support region using its common indexed grid.",
        ),
    ),
    query_level=4,
    judgment=FinalJudgment(
        "swept_envelope",
        shortcut="Test the initial and final centers of mass only.",
        witness="C contains the endpoints and loses the center of mass at the outward guide corner. Convex support reduces the full test to all visible guide corners.",
    ),
    review_notes=(
        "Convexity reduces coverage to all guide turns, including the interior turn that invalidates the endpoints-only shortcut.",
    ),
    source_positions=(1, 2, 3, 5, 6),
)
