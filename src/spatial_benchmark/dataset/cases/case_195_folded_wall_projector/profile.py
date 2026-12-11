"""Private graph for projected width, finite post and continuous folded tape geometry."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "Actual point-source illumination of the calibrated removable test card.",
        "Common optical scale records the gobo width, its depth and the test-card position.",
        "Terrace photo shows both receiving heights and each registered full tape route.",
        "Independent aisle crop registers both sides and faces of the blocking post.",
    ),
    steps=(
        Step(
            "lamp",
            "I",
            ("v1", "v2"),
            "Invert the observed footprint magnification to find the fitted lamp setback.",
        ),
        Step(
            "field",
            "I",
            ("lamp", "v2"),
            "Project the complete allowed optical wedge onto both receiving depths.",
        ),
        Step(
            "shadow",
            "I",
            ("lamp", "v4"),
            "Project the finite post as a continuous dark wedge.",
        ),
        Step(
            "join",
            "J",
            ("field", "shadow"),
            "Form the illuminated region left after blocking.",
        ),
        Step(
            "test",
            "Q",
            ("join", "v3"),
            "Check every section and both tape edges along each complete path.",
        ),
    ),
    query_level=2,
    source_positions=(1, 2, 4, 5),
    packet_sha256="4a174450c0e6b528a784b0d6c8620a01579e6eee9651c5b32a45754ae298f27a",
    interfaces=(
        "Projector booth to raised receiving terrace",
        "Front and raised tape planes",
    ),
    judgment=FinalJudgment("feasibility"),
)
