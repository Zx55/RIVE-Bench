"""Reviewed minimal geometric argument."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    packet_sha256="67291189e07f11e010856e46b48bd48b8bff54434095e57cc48b2f9cb288696e",
    sources=(
        "The photograph fixes the long and short external spans of the crate.",
        "The keyed cradle determines which span stands vertical.",
        "Every jamb width and each lintel and floor share a calibrated datum.",
    ),
    steps=(
        Step(
            "register",
            "B1",
            ("v1", "v2"),
            "Locate the upright dimensions in the keyed cradle.",
        ),
        Step(
            "verdict",
            "Q",
            ("register", "v3"),
            "Subtract each local floor before testing jamb and lintel.",
        ),
    ),
    query_level=2,
    interfaces=("installed crate cradle", "stepped lintels"),
    judgment=FinalJudgment(kind="feasibility"),
    source_positions=(2, 3, 4),
)
