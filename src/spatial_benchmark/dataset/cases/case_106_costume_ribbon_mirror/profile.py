"""Source graph for the installed finite mirror and the two-leg mask constraint."""

from spatial_benchmark.dataset.authoring.difficulty import (
    AliasWitness,
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    packet_sha256="61e70e52eb6b005c6927d7eabb00cdd1ec7b017f125718e63ff7ac97a821025b",
    sources=(
        "The same-height eye discs and near divider lips establish a registered frame.",
        "Both blue ribbon endpoints have their marked fixed location.",
        "The mirror-rail calibration gives two possible pane intervals on X=16.",
        "The independent fitted lever identifies the actually locked pane datum.",
        "The fixed inner mask is in front of the mirror and has two measured lips.",
    ),
    steps=(
        Step(
            "mount",
            "B2",
            ("v3", "v4"),
            "Choose the finite mirror interval corresponding to the mechanically engaged detent.",
            AliasWitness(
                "Set the movable mirror to the other physically compatible detent.",
                "The alternative installed stop admits B in place of C.",
                "The fitted index latch engages stop I.",
                nonlocal_resolution=True,
            ),
        ),
        Step(
            "virtual",
            "I",
            ("mount", "v2"),
            "Unfold both reflected boundary rays behind the active mirror plane.",
        ),
        Step(
            "project",
            "J",
            ("virtual", "v1", "v5"),
            "Find the interval swept by both endpoint rays at both crossings of the inner mask, the near divider, and the actual pane.",
        ),
        Step(
            "all",
            "Q",
            ("project",),
            "Require the entire ribbon interval to fit at each crossing.",
        ),
    ),
    query_level=4,
    interfaces=(
        "registered mirror lock",
        "near divider",
        "two crossings of the inner mask",
    ),
    source_positions=(1, 2, 4, 5, 6),
    judgment=FinalJudgment(
        "feasibility",
        shortcut="Check the inner mask only on the eye-to-mirror leg.",
        witness="This accepts CD because D passes the first crossing and hits the upper lip on return. Checking only the center accepts BCD.",
    ),
)
