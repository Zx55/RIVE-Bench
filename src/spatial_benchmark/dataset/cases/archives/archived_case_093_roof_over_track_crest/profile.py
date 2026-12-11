"""Private source graph and observation roles."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "The fixed spacer sets the crest station and peak height. The two sloping flanks drop one rise per horizontal step.",
        "The span endpoints and level roof are tied to the track scale; the candidates have different rigid carrier top offsets.",
    ),
    steps=(
        Step(
            "profile",
            "I",
            ("v1",),
            "Register the installed triangular track profile to the roof stations.",
        ),
        Step(
            "maximum",
            "I",
            ("profile", "v2"),
            "Find the peak restricted to the finite covered span. An internal crest cannot be tested from its end heights alone.",
        ),
        Step(
            "verdict",
            "Q",
            ("maximum", "v2"),
            "Compare the maximum continuous carrier-top level with the roof underside.",
        ),
    ),
    query_level=2,
    interfaces=("Track section with seated crest spacer",),
    packet_sha256="391a4e1a99ac17b8e7043b2f2748c7e7127ffc63c46403756aac03cfca8e1c11",
    source_positions=(1, 2),
    judgment=FinalJudgment(
        kind="swept_envelope",
        shortcut="span endpoints only",
        witness="span endpoints only yields BC; full evaluation yields B.",
        query_steps=("maximum",),
    ),
)
