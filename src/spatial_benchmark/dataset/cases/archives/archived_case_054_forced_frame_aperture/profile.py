"""Source graph for the alternative collinear seats and full-outline aperture."""

from spatial_benchmark.dataset.authoring.difficulty import (
    AliasWitness,
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    packet_sha256="8d88f2364a7669f85511779fdae88436f50171207b4e5124f126e6ca24769874",
    sources=(
        "Near white sight in the registered YZ plane at X=3.",
        "Far white sight in the registered YZ plane at X=9.",
        "Both bounds of the installed X=3 opening.",
        "Each colored outline in the far X=9 survey.",
        "The independent depth rail shows which of two compatible collinear eyepieces is actually fitted.",
    ),
    steps=(
        Step(
            "hole",
            "B2",
            ("v1", "v2", "v5"),
            "Align the two white sights and solve the registered eye on the occupied part of the line.",
            AliasWitness(
                "Use the unused front eyepiece, which also aligns with the sights.",
                "Its smaller image would admit A as well as D.",
                "The depth-rail latch marks the rear fitting.",
                nonlocal_resolution=True,
            ),
        ),
        Step(
            "projection",
            "J",
            ("hole", "v4"),
            "Project the complete two-dimensional far bounds to the near aperture.",
        ),
        Step(
            "test",
            "Q",
            ("projection", "v3"),
            "Require all four projected edges to fit.",
        ),
    ),
    query_level=4,
    interfaces=(
        "aligned white sights",
        "two collinear depth positions",
        "finite mask and full outlines",
    ),
    source_positions=(1, 2, 4, 5, 6),
    judgment=FinalJudgment(
        "feasibility",
        shortcut="Treat the other collinear seat as installed or test just outline centers.",
        witness="The other seat admits AD. The center-only check admits ABD.",
    ),
)
