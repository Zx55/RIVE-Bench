"""Structural profile of the planar bed and the four clipped volumes."""

from spatial_benchmark.dataset.authoring.difficulty import DifficultyProfile, Step

PROFILE = DifficultyProfile(
    packet_sha256="62b1e13fcb73df9e55729035e83812031850a1daa5577b33ac6b25b5212dbc2d",
    sources=(
        "The east grade face fixes the signed rise per unit of run.",
        "The independent north grade face fixes the transverse rise.",
        "Sealed walls enclose four measured footprints on the common orientation grid.",
        "The locked line and measured tank reveal both the cutoff and demanded volume.",
    ),
    steps=(
        Step(
            "registration",
            "B0",
            ("v1", "v2", "v3"),
            "Match the named grade directions and their common grid to the sealed plan.",
        ),
        Step(
            "surface",
            "I",
            ("registration",),
            "Recover the bed height over the plan from the two observed directional grades.",
        ),
        Step(
            "verdict",
            "Q",
            ("surface", "v4"),
            "Clip each sealed footprint to the held waterline and compare its positive wet volume with the stock tank.",
        ),
    ),
    query_level=4,
    review_notes=(
        "Above-water portions contribute zero capacity. A signed integral would wrongly reject D.",
    ),
    source_positions=(1, 2, 4, 5),
)
