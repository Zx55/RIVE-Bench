"""Evidence profile for the revised frozen service linkage originals."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "Square-headed link, center-to-center endpoints, and local ruler.",
        "Round-headed link, center-to-center endpoints, and local ruler.",
        "Installed outer pins, purple and brass side keys, and upper frame marks.",
        "Open selector half relative to the purple and brass side keys.",
        "Stationary bore, direction arrow, shoe outline, and two detents.",
        "Docked tray and both outer frame marks and tray corner keys.",
        "Reversed uncovered tray with the same keys and four colored puck positions.",
    ),
    steps=(
        Step(
            "elbow_candidates",
            "J",
            ("v1", "v2", "v3"),
            "Intersect both measured link-length loci about the installed outer pins.",
        ),
        Step(
            "pivot",
            "J",
            ("elbow_candidates", "v3", "v4"),
            "Identify the circle intersection on the open side of the keyed selector.",
        ),
        Step(
            "dock_frame",
            "B1",
            ("v3", "v6"),
            "Transfer the signed pin-line chart through the corresponding outer frame marks.",
        ),
        Step(
            "tray_frame",
            "B1",
            ("dock_frame", "v6", "v7"),
            "Recover puck positions from the reversed tray's matching corner keys.",
        ),
        Step(
            "shoe_sweep",
            "I",
            ("pivot", "v3", "v5"),
            "Seat the fixed bore at the recovered pivot and form the swept rectangle from the arrow and detents.",
        ),
        Step(
            "puck_contact",
            "Q",
            ("shoe_sweep", "tray_frame"),
            "Determine which puck discs meet the shoe at any point along the complete stroke.",
        ),
    ),
    judgment=FinalJudgment(
        kind="swept_envelope",
        shortcut="Inspect the shoe only at its two detents.",
        witness="Red and Amber intersect the translated rectangular envelope only within the stroke.",
    ),
    query_level=3,
    review_notes=(
        "The longitudinal-midpoint shortcut gives ABC in the revised packet instead of BC.",
        "Both true contacts occur in the interior of the stroke.",
    ),
    packet_sha256="a373b05427f8d46f9d10838de3253c1556efb1af39bcbea1ab2eef905dbaca19",
)
