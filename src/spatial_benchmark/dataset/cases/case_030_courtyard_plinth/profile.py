"""Evidence profile for the frozen courtyard plinth originals."""

from spatial_benchmark.dataset.authoring.difficulty import DifficultyProfile, Step

PROFILE = DifficultyProfile(
    sources=(
        "Underside outer boundary and four distinctive plinth feet.",
        "Matching foot impressions, slot drain, slate band, and bronze band.",
        "Observer socket center tied to the slate band and drain geometry.",
        "Ball-upright foot centers tied to the bronze band and drain geometry.",
    ),
    steps=(
        Step(
            "foot_handedness",
            "B1",
            ("v1", "v2"),
            "Match the asymmetric foot impressions and reverse the underside chirality.",
        ),
        Step(
            "upright_footprint",
            "I",
            ("foot_handedness", "v1"),
            "Recover the old opaque footprint from the registered underside outline.",
        ),
        Step(
            "court_frame",
            "B0",
            ("v2", "v3", "v4"),
            "Register the observer and ball centers through the two distinct shared paving bands.",
        ),
        Step(
            "occlusion",
            "Q",
            ("upright_footprint", "court_frame"),
            "Test which same-height observer-to-ball ray intersects the old footprint.",
        ),
    ),
    query_level=1,
    packet_sha256="d749304f1da6d12625f49f3450248d8bd5c8ed4e62cd6a8e7901631d6fea250d",
)
