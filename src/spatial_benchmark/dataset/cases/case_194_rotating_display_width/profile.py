"""Reviewed dependency graph for the rectangular continuous silhouette."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "Front cabinet photo fixes the four-corner long face width.",
        "Matching end cabinet photo fixes its finite perpendicular depth.",
        "Installed dial shows the start direction and the fitted hard stop.",
        "Square-on rack shows both signed edges of each guide relative to the rotation axis.",
    ),
    steps=(
        Step(
            "shape",
            "I",
            ("v1", "v2"),
            "Recover both perpendicular cabinet plan dimensions.",
        ),
        Step(
            "terminal",
            "Q",
            ("shape", "v3", "v4"),
            "Check every supported silhouette from start to the stop against each guide.",
        ),
    ),
    query_level=2,
    source_positions=(1, 3, 4, 5),
    packet_sha256="dd0b2e9ebf5e946e80b788fedc4c03460f1031ffbcbe6c351fa5f28ff05b3b98",
    judgment=FinalJudgment(
        "swept_envelope",
        "Compare total guide widths or only compare the start and stop.",
        "The widest guide A obstructs one side of the centered sweep. Endpoint-only admits all four, and the continuous check gives BD.",
    ),
)
