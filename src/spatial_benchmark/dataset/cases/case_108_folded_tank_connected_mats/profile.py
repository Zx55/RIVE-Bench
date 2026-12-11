"""Shortest observed inference for the folded tank and spill connectivity."""

from spatial_benchmark.dataset.authoring.difficulty import (
    AliasWitness,
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    packet_sha256="6fbc99ac370cba25d30978722741dd4c53d09f1eb4cb76a554e9259fecdf7ca5",
    sources=(
        "The paired X section records both crease locations and the valley and edge elevations.",
        "The longitudinal section records the common slope along both folds.",
        "Two possible overflow lips and the dividing spill sill share one elevation datum.",
        "The physical return pipes identify which of the two stop lips the feed reaches.",
        "The dry plan registers all four rectangular mats and their bed assignments.",
    ),
    steps=(
        Step(
            "rise",
            "J",
            ("v1", "v2"),
            "Recover the piecewise-affine floor in both connected sections.",
        ),
        Step(
            "level",
            "B2",
            ("v3", "v4"),
            "Trace the live return and compare its stop lip with the dividing sill.",
            AliasWitness(
                "Use the other manifold continuation across the fitting.",
                "The raised connected level changes AB to BD.",
                "The live continuous feed tube reaches port L.",
                nonlocal_resolution=True,
            ),
        ),
        Step(
            "extrema",
            "J",
            ("rise", "v5"),
            "Evaluate wet and dry witnesses at mat ends and relevant interior creases.",
        ),
        Step(
            "area",
            "Q",
            ("extrema", "level"),
            "Require a connected bed and strict floor extrema on both sides of the water level.",
        ),
    ),
    query_level=4,
    source_positions=(1, 2, 4, 5, 6),
    judgment=FinalJudgment(
        "feasibility",
        shortcut="Test the four corners or flood the disconnected bed at the same low level.",
        witness="Corners alone give B. The erroneous flood in the disconnected bed gives ABC.",
    ),
    interfaces=(
        "two surveyed tank folds",
        "port-return continuity",
        "spill sill above the lower level",
    ),
)
