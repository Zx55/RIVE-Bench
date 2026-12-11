"""Private evidence profile for the reviewed packet."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "Seating and first opening with common floor bay stripe.",
        "Middle gallery looking from the side, registering both doors and shared yellow stair rail.",
        "Terminal foyer shows the mounted yellow sign and farther doorway; the rail and strips identify depth and signed lateral offsets.",
    ),
    steps=(
        Step(
            "state",
            "I",
            ("v1", "v2", "v3"),
            "Register two offset doorway cuts in a common hallway frame",
        ),
        Step(
            "query",
            "Q",
            ("state",),
            "Intersect each direct sightline with both finite door apertures",
        ),
    ),
    query_level=2,
    source_positions=(1, 3, 4),
    packet_sha256="b87d92f39ef0892a8b2f6d7b55c4f8aa5e791fa0da42b6eb489ab9a2dffdb9c3",
    topology="Depth is readable from equal floor bays and visible wall joints. Distinct colors are applied to actual rails, planks and door reveals. No overlay rays appear in simplified solver images.",
    judgment=FinalJudgment({1: "local", 2: "feasibility", 3: "interior_events"}[2]),
)
