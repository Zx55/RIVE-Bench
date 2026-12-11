"""Evidence profile for the frozen gallery casing originals."""

from spatial_benchmark.dataset.authoring.difficulty import DifficultyProfile, Step

PROFILE = DifficultyProfile(
    sources=(
        "Closed casing spanning the green and blue stops over the common tile grid.",
        "Open green recess; its inner wall and the green stop in the tile chart.",
        "Opposite blue recess; its inner wall and the blue stop in a reversed tile chart.",
        "Green stop, brass centerline, and four floor socket centers.",
    ),
    steps=(
        Step(
            "green_core_face",
            "I",
            ("v2",),
            "Locate the inner face from the green stop.",
        ),
        Step(
            "blue_core_face",
            "B1",
            ("v1", "v3"),
            "Reverse the blue recess's inward reading from the full casing span.",
        ),
        Step(
            "hidden_midpoint",
            "I",
            ("green_core_face", "blue_core_face"),
            "Take the midpoint of the two recovered axial core faces.",
        ),
        Step(
            "plan_center",
            "B0",
            ("hidden_midpoint", "v1", "v4"),
            "Place the axial reading on the brass centerline from the shared green stop.",
        ),
        Step(
            "nearest",
            "Q",
            ("plan_center", "v4"),
            "Rank the socket centers by their two-dimensional plan distances.",
        ),
    ),
    query_level=1,
    review_notes=(
        "The casing midpoint selects D and longitudinal distance alone selects B; the full comparison selects C.",
    ),
    packet_sha256="c583a0f170ab9cdf101a56ed2b5feb34668fbb3846cc7b1aa6e5d33300e070ff",
)
