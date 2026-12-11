from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "Four marked mouths and exactly the same bench and boulder at the brass marker.",
        "Arrow blade, tilted wooden notch and visible ends of the same bench.",
    ),
    steps=(
        Step(
            "direction",
            "B1",
            ("v1", "v2"),
            "Map the arrow into the four-way junction frame.",
        ),
        Step(
            "entrance",
            "Q",
            ("direction",),
            "Test which opening receives the horizontal ray.",
        ),
    ),
    query_level=1,
    source_positions=(2, 3),
    judgment=FinalJudgment(
        "local",
        "Using the other arrow pose gives entrance B instead of A. Image 1 alone cannot determine the selected arrow pose.",
        "default key A, alternate B",
    ),
    packet_sha256="3615623f3db8c2df1debe3b07e664a35174a4845cf0a6d7d37f4ee48b43f2d89",
)
