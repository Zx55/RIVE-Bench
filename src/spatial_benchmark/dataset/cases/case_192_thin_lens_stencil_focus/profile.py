"""Evidence graph for the sharp full-width image."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "Bench record shows the reference stencil and its sharply focused calibration card about the same lens.",
        "Registered test stencil support and full span are exposed.",
        "Screen rack separates travel stops from each screen's open span.",
    ),
    steps=(
        Step(
            "lens",
            "I",
            ("v1",),
            "Use the sharp calibration conjugates to determine the fitted lens's focal length.",
        ),
        Step(
            "picture",
            "I",
            ("lens", "v2"),
            "Find the actual focus plane and image width for the test stencil.",
        ),
        Step(
            "compare",
            "Q",
            ("picture", "v3"),
            "Check whether both the rail reach and the available full screen width suffice.",
        ),
    ),
    query_level=2,
    source_positions=(2, 3, 4),
    packet_sha256="4fae42b01b97c5791297f480b686b644a05778c35b11d1bc8470bb1997a12f56",
    judgment=FinalJudgment("feasibility"),
)
