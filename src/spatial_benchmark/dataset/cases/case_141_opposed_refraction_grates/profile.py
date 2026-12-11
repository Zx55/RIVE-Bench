"""The reviewed source-only geometric inference and final judgment."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    packet_sha256="941b95484984666d1ba862b2c484dc5348ec0f3e7cbad8a07fd30712b11eb643",
    sources=(
        "The installed depth bench shows physical water and floor surfaces and the flush slat level.",
        "The hood guide and datum give the first surface hit and registered 4:3 incident slope.",
        "The alternatives have two finite gaps with their exact signed endpoints measured along the same rail.",
    ),
    steps=(
        Step(
            "slope",
            "I",
            ("v2",),
            "Compute the refracted slope from the marked first direction.",
        ),
        Step(
            "tag",
            "J",
            ("slope", "v1", "v2"),
            "Carry the first observed entry to the submerged target depth.",
        ),
        Step(
            "entry",
            "I",
            ("tag", "slope"),
            "Apply the reflected sign of the opposed incident direction to find its surface entry.",
        ),
        Step(
            "verdict",
            "Q",
            ("entry", "v2", "v3"),
            "Require both entry points to be inside that alternative's openings.",
        ),
    ),
    query_level=4,
    interfaces=("water surface and flush grate", "submerged tag plane"),
    source_positions=(1, 2, 4),
    judgment=FinalJudgment(kind="feasibility"),
)
