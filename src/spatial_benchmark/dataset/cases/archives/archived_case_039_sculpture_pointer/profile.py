"""Structural profile of the two signed projections and final plan angles."""

from spatial_benchmark.dataset.authoring.difficulty import (
    AliasWitness,
    DifficultyProfile,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "The front projection shows brass base and red tip pendants between the teal double-striped and cream one-banded blocks.",
        "The perpendicular side projection shows those same pendants between the copper two-bolt and teal double-striped blocks.",
        "The overhead registers both block pairs and exposes the spare spokes' bases and pointed ends while the hood conceals the true pointer.",
    ),
    steps=(
        Step(
            "side_frames",
            "B1",
            ("v1", "v2", "v3"),
            "Register the signed horizontal axes from the matching four blocks and floor grid.",
        ),
        Step(
            "actual_ends",
            "B2",
            ("v1", "v2", "side_frames"),
            "Combine the two projections of the actual red tip and brass base into an oriented plan displacement.",
            AliasWitness(
                "The loose bracket includes a red pointer-like part and a brass fitting very similar to the inspection tabs.",
                "Using its exposed direction instead of the hanging tabs changes the tested angle set.",
                "The bolts and bench mount identify the spare, while the actual pendants hang from long vertical stems beneath the housing.",
            ),
        ),
        Step(
            "spare_directions",
            "I",
            ("v3", "side_frames"),
            "Recover each orientation from the center of its round mounting boss to its colored tip.",
        ),
        Step(
            "angles",
            "Q",
            ("actual_ends", "spare_directions"),
            "Check which complete spoke directions form angles strictly beyond 90 degrees.",
        ),
    ),
    query_level=3,
    source_positions=(2, 3, 4),
    packet_sha256="5d3cf1e4c24977f5850c12c9d031bd9d7441bf576be87010eee288c7e9163010",
)
