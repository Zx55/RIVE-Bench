"""Profile of the photographed evidence and required geometric judgments."""

from spatial_benchmark.dataset.authoring.difficulty import DifficultyProfile, Step

PROFILE = DifficultyProfile(
    packet_sha256="d667decde25abd26dba024a1004e19c0d7f72f44ae2172de9cd522f5f4939dd1",
    sources=(
        "First mounted sleeve has a visible port and engraved signed height-plane coordinates.",
        "Second mounted sleeve has the same fitting key and an independent open interval.",
        "Rear cap row provides four aligned labels and neutral center inserts in the horizontal section.",
    ),
    steps=(
        Step(
            "parts",
            "B1",
            ("v1", "v2"),
            "Match the two installed slot bodies by their fixed frame and visible fitting keys.",
        ),
        Step(
            "cross",
            "J",
            ("parts", "v3"),
            "Project each port-to-cap ray to both installed slot positions.",
        ),
        Step(
            "both",
            "Q",
            ("cross",),
            "Intersect the two candidate sets. The near opening excludes B and the far opening excludes D.",
        ),
    ),
    query_level=2,
    interfaces=("near to far keyed sleeve", "far sleeve to service cap row"),
    source_positions=(1, 2, 4),
)
