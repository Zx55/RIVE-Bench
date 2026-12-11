"""Evidence profile for the frozen potting stand originals."""

from spatial_benchmark.dataset.authoring.difficulty import DifficultyProfile, Step

PROFILE = DifficultyProfile(
    sources=(
        "Three wet footprints and the four candidate pot centers.",
        "Underside foot triangle and brass eye center.",
    ),
    steps=(
        Step(
            "foot_triangle",
            "B1",
            ("v1", "v2"),
            "Use the distinct edge lengths to bind the two triangles with reversed winding.",
        ),
        Step(
            "eye_position",
            "I",
            ("foot_triangle", "v2"),
            "Recover the hanging eye's former plan location with the reflected correspondence.",
        ),
        Step(
            "nearest",
            "Q",
            ("eye_position", "v1"),
            "Rank the pot-center distances to the recovered point.",
        ),
    ),
    query_level=1,
    review_notes=(
        "The uniquely keyed triangle fixes the signed match without a plausible local alias.",
    ),
    packet_sha256="6b2ebdfa5288c29648207de04cc419f1cef3fff5b4acc089fd69e3dbf252e511",
)
