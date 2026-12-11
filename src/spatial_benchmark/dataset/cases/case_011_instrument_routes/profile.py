"""Evidence profile for the frozen instrument routes originals."""

from spatial_benchmark.dataset.authoring.difficulty import (
    AliasWitness,
    DifficultyProfile,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "Keyed copper pad footprints and each intake cart's unique badge.",
        "Closed pawls identify which intake cart engages each shuttle.",
        "Closed couplers and matching-ring dolly plaques with eccentric index pins.",
        "The same ring plaques in the direction of travel and separate routes to two thresholds.",
        "One-bar dock with the case key, screws, and probes A and B.",
        "Three-bar dock with the reversed case key, screws, and probes C and D.",
    ),
    steps=(
        Step(
            "intake",
            "B0",
            ("v1",),
            "Associate each open pad footprint with its intake cart.",
        ),
        Step(
            "shuttle",
            "B0",
            ("intake", "v2"),
            "Track each case by its engaged pawl pair.",
        ),
        Step(
            "delivery",
            "B0",
            ("shuttle", "v3"),
            "Track each case onto the engaged dolly.",
        ),
        Step(
            "indexed_dolly",
            "B2",
            ("delivery", "v4"),
            "Match each identical plaque by whether its pin leads or trails the ring.",
            AliasWitness(
                "Exchange the two dollies when carrying identity from the lock into the fork.",
                "The exchanged fork assignment makes probe B contact instead of A and D.",
                "Index pin order relative to the guides survives the change from rightward to forward travel.",
            ),
        ),
        Step(
            "dock",
            "B0",
            ("indexed_dolly", "v4", "v5", "v6"),
            "Follow the guides and match the distinctive threshold bars in both docks.",
        ),
        Step(
            "probe_frame",
            "B1",
            ("dock", "v5", "v6"),
            "Use the fixed keys and screws to align, reversing both axes in the second dock.",
        ),
        Step(
            "contact",
            "Q",
            ("probe_frame", "v1"),
            "Check each projected probe within the carried pad's longitudinal and transverse bounds.",
        ),
    ),
    query_level=2,
    interfaces=(
        "One-bar threshold into the first test dock",
        "Three-bar threshold into the second test dock",
    ),
    packet_sha256="8ecd05dd80a48d3d99728338ff658825987eff0b8abf25dc79fc5b7263f0b117",
)
