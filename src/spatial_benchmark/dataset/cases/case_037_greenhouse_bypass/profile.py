"""Evidence profile for the frozen greenhouse bypass originals."""

from spatial_benchmark.dataset.authoring.difficulty import DifficultyProfile, Step

PROFILE = DifficultyProfile(
    sources=(
        "Inlet, actual service spool, tee, and pipe tag 29.",
        "Tag 34, mint arm, first open cross, and tag 52.",
        "Tags 17, 29, and 34; unjoined high and low pipes at the crossing.",
        "Tag 52, second cross, and tags for the through arm.",
        "Tag 61, chives feed, and the disconnected sage overpass.",
    ),
    steps=(
        Step(
            "spans",
            "B0",
            ("v1", "v3"),
            "Match the inlet header and service-marked branch.",
        ),
        Step("first_cross", "B0", ("spans", "v2"), "Follow tag 34 to the first cross."),
        Step(
            "second_cross",
            "B0",
            ("first_cross", "v4"),
            "Match both ends of the tag-52 span.",
        ),
        Step(
            "feeds",
            "B0",
            ("second_cross", "v5"),
            "Match tag 61 to the downstream feed.",
        ),
        Step(
            "reach",
            "Q",
            ("feeds", "v1", "v2", "v3", "v4", "v5"),
            "Remove SERVICE and trace only actual socket connections across the photographed graph.",
        ),
    ),
    query_level=3,
    review_notes=(
        "The pipe graph belongs to the query. The entire photographed network is in one greenhouse bay.",
    ),
    packet_sha256="cf173cad46dda2a674779651e10302f5887c64b6427f958d087e5c43be3a7384",
)
