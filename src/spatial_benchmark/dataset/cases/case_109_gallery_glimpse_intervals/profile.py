"""Profile of the necessary geometry for four continuous walking paths."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    packet_sha256="c6a583edbb294b43c4992b4143a021286ed540bd413f9ff033050ee9f2ad6022",
    sources=(
        "The registered floor maps bind the starts, corners and ends of four paths.",
        "The installed near jamb provides the usable first opening.",
        "The far partition separates two openings and locates the white tag.",
    ),
    steps=(
        Step(
            "frame",
            "B1",
            ("v1", "v2", "v3"),
            "Put both partitions, the tag and the paths in one floor frame.",
        ),
        Step(
            "view",
            "I",
            ("frame", "v3"),
            "Recover the viewing ray at each floor position.",
        ),
        Step(
            "gates",
            "J",
            ("view", "v2"),
            "Bind the same ray to the near and far openings.",
        ),
        Step(
            "verdict",
            "Q",
            ("gates", "v1"),
            "Clip both legs by both partitions and merge adjacent visible intervals only across a visible bend.",
        ),
    ),
    query_level=4,
    judgment=FinalJudgment(
        kind="interior_events",
        shortcut="Classify each walking path from the start and end visibility or count each leg in isolation.",
        witness="A and B have the same visible endpoints yet one and two connected components respectively. D is visible only in the interior of one leg.",
    ),
    interfaces=(
        "walking floor and near partition",
        "near and far apertures",
        "tag alcove",
    ),
    source_positions=(1, 2, 4),
)
