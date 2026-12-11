"""Structural profile of the two universal grade limits and installed ramps."""

from spatial_benchmark.dataset.authoring.difficulty import DifficultyProfile, Step

PROFILE = DifficultyProfile(
    packet_sha256="b7c70033a05ccf0633e0a83fc2c59e6ee69b21a074de1ec70fb1585a4418c250",
    sources=(
        "The plan uniquely binds lettered lanes to their color-coded ramp head.",
        "Each side section shows a finite rise and run on its own grid.",
        "The two visibly indexed gauges are the lower and upper limits.",
    ),
    steps=(
        Step(
            "binding",
            "B0",
            ("v1", "v2"),
            "Use the installed head colors to associate the detached ramp profiles with their lane letters.",
        ),
        Step(
            "answer",
            "Q",
            ("binding", "v3"),
            "Compare each rise-to-run ratio with both photographed grade limits.",
        ),
    ),
    query_level=2,
    source_positions=(1, 3, 4),
)
