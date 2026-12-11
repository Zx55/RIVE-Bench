from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "The released point, labeled gutters, rectangular footprint and all four notch-keyed canopy corners.",
        "Four raised mounting shoes and a common level cross-braced rim. The near/far corners share the same shoe shapes as in the plan.",
    ),
    steps=(
        Step(
            "registered",
            "B1",
            ("v1", "v2"),
            "Register corner shoes and the labeled perimeter.",
        ),
        Step(
            "rolled", "Q", ("registered",), "Find the first edge on the downhill ray."
        ),
    ),
    query_level=1,
    source_positions=(1, 2),
    judgment=FinalJudgment(
        "local",
        "Using screen tilt alone cannot recover which apparent edge is uphill. The alternate roof turns the dominant slope between different gutters with the same plan and release point.",
        "default key A, alternate D",
    ),
    packet_sha256="ae9bcda22e21911050fd51a87b5e3ef66fd6fe21d399ec7694e290f0851a85f1",
)
