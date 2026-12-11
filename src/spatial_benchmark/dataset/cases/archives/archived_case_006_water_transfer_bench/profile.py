"""Evidence profile for the frozen water transfer bench originals."""

from spatial_benchmark.dataset.authoring.difficulty import DifficultyProfile, Step

PROFILE = DifficultyProfile(
    sources=(
        "Supply tanks' waterlines and the shared horizontal rack marks.",
        "Continuous hose, engaged fittings, triangle supply, and sealed ring outlet.",
        "Receiver outlet rims and the matching rack marks.",
    ),
    steps=(
        Step(
            "supply_identity",
            "B0",
            ("v1", "v2"),
            "Identify the supply that is visibly connected to the receiver.",
        ),
        Step(
            "elevation_frame",
            "B0",
            ("v1", "v3"),
            "Bind the two shared rack marks as elevation datums.",
        ),
        Step(
            "receiver_level",
            "I",
            ("supply_identity", "elevation_frame"),
            "Transfer the connected supply waterline using the equal-elevation premise.",
        ),
        Step(
            "outlet",
            "Q",
            ("receiver_level", "v3"),
            "Keep only fully submerged rims and rank the surviving outlets by height.",
        ),
    ),
    query_level=2,
    packet_sha256="dc279c71906104d78192bd663e040b2a7d8c16f19eefa0b7935e851ee4f47b45",
)
