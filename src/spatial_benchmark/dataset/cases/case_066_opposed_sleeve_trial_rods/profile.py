"""Reviewed rod binding, eccentric face registration, and bore clearance."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "Rod plan records the signed Y offsets and the finite X endpoints.",
        "Rod elevation records the two Z ordinates of each matching piece.",
        "The fixed fixture survey gives both axial spans and both usable bore radii.",
        "The independent installed rear key resolves the eccentric bore center.",
    ),
    steps=(
        Step(
            "rods",
            "B1",
            ("v1", "v2"),
            "Recover the four rigid rods in registered three dimensions.",
        ),
        Step(
            "finite_sleeves",
            "I",
            ("v3", "v4"),
            "Bind the installed face to the two finite clear sections.",
        ),
        Step(
            "spans",
            "J",
            ("rods", "finite_sleeves"),
            "Test whether each bounded rod spans both sleeve end faces.",
        ),
        Step(
            "clear",
            "J",
            ("rods", "finite_sleeves"),
            "Interpolate each rod at both end faces of each sleeve and test the continuous transverse envelope.",
        ),
        Step(
            "verdict",
            "Q",
            ("spans", "clear"),
            "Require all four face depths and safe clearance throughout.",
        ),
    ),
    query_level=4,
    interfaces=(
        "Registered straight rods",
        "Near fixed sleeve",
        "Rear keyed eccentric sleeve",
    ),
    packet_sha256="032e29f41b26d9c235b65b7aca1b1dd2b183832fc0343aff5d1f84362eca6124",
    source_positions=(1, 2, 4, 5),
    judgment=FinalJudgment(
        kind="swept_envelope",
        shortcut="Extend each trial rod indefinitely along its recovered axis.",
        witness="The infinite extensions admit A and C. C is visibly too short for the second sleeve.",
        query_steps=(),
    ),
)
