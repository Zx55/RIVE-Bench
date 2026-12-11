"""The reviewed source-only geometric inference and final judgment."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    packet_sha256="749d95b6bd769e719f03f785c0e026a56a94aecd6a4dade1e13f7cfa93c1666d",
    sources=(
        "The west installed mirror and aligned low guide show the reflected label's y coordinate.",
        "The north guide and reflective side locate the label x coordinate independently.",
        "One divider chart displays both aperture edges and all four candidate viewing positions.",
    ),
    steps=(
        Step(
            "west",
            "I",
            ("v1",),
            "A perpendicular sight ray fixes the hidden label's lateral ordinate.",
        ),
        Step(
            "north",
            "I",
            ("v2",),
            "The other perpendicular sight ray fixes its independent abscissa.",
        ),
        Step(
            "target",
            "J",
            ("west", "north"),
            "Intersect both inward reflected lines in the shared frame.",
        ),
        Step(
            "verdict",
            "Q",
            ("target", "v3"),
            "Check direct rays through the registered divider openings.",
        ),
    ),
    query_level=4,
    interfaces=("west silver face", "north silver face", "divider"),
    source_positions=(1, 2, 3),
    judgment=FinalJudgment(kind="feasibility"),
)
