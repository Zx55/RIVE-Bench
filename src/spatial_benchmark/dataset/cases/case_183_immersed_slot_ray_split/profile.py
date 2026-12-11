"""Shortest reviewed inference from the sufficient originals."""

from spatial_benchmark.dataset.authoring.difficulty import (
    AliasWitness,
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    packet_sha256="28e20431215149c12723afda9f9b7f48f8b903506b8e58f7a64f27aba1ca326c",
    sources=(
        "The nozzle section registers four signed incoming directions, their origins, and the finite baffle.",
        "Two reference inserts show distinct geometric ray slopes in air and liquid.",
        "The return union identifies which of the two marked gauge heights applies.",
        "The lower crop records both lips of the outer inspection slot in the same metric scale.",
    ),
    steps=(
        Step(
            "tank",
            "I",
            ("v1",),
            "Read each nozzle's origin and signed approach direction, and register the baffle lips.",
        ),
        Step(
            "gauge",
            "B2",
            ("tank", "v3"),
            "Bind the right interface height to the hydraulically connected tank.",
            alias=AliasWitness(
                "Either sight tube looks like an operating level from the front.",
                "The unused level predicts B rather than BD.",
                "The actual return pipe meets only the higher gauge.",
            ),
        ),
        Step(
            "ray",
            "J",
            ("gauge", "v2", "v4"),
            "Match the signed incident ray to one calibration family and propagate the bent ray to both gates.",
        ),
        Step(
            "answer",
            "Q",
            ("ray",),
            "Check the baffle and the outer slot separately; require clearance through both.",
        ),
    ),
    query_level=3,
    interfaces=(
        "active tank and gauge",
        "signed ray calibration",
        "inner baffle",
        "outer slot",
    ),
    judgment=FinalJudgment(
        "feasibility",
        shortcut="Apply one common signed horizontal offset or test just the outer slot.",
        witness="One rightward shallow offset gives C; outer-only ABD; baffle-only BCD; both BD.",
    ),
    source_positions=(1, 3, 4, 5),
)
