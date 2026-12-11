"""Private source graph and observation roles."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "The gap between the engaged and free contact faces fixes the maximum dead travel.",
        "The seated stop marks give both forward strokes and the common reversing stroke.",
        "Each lug is labeled on the stationary carriage frame and the hard stop is fixed to that frame.",
    ),
    steps=(
        Step(
            "drive",
            "I",
            ("v1",),
            "Use the visible pawl and backlash gap to derive which drive motion transmits.",
        ),
        Step(
            "events",
            "I",
            ("drive", "v2"),
            "Advance from the slack side, then recover the slack exposed by the backstroke while the carriage stays held.",
        ),
        Step(
            "bounded",
            "J",
            ("events", "v3"),
            "Compare the lug against the first-stroke reachable extent and the final newly swept interval.",
        ),
        Step(
            "verdict",
            "Q",
            ("bounded", "v3"),
            "Clip the final interval against the independent hard stop to decide first reach.",
        ),
    ),
    query_level=4,
    interfaces=(
        "Pawl and seated backlash spacer",
        "Keyed cam stroke sample",
        "Carriage stops and keyed test lugs",
    ),
    packet_sha256="28e1beec04620cfc5e6935242c73144c9d73db255e3e4ec581e912d13ab19ded",
    source_positions=(1, 2, 3),
    judgment=FinalJudgment(
        kind="interior_events",
        shortcut="Assuming the final stroke reaches the hard stop.",
        witness="The stop-only rule yields ACD. D's final drive travels one tick against two ticks of slack, so the actual key is AC.",
        query_steps=(),
    ),
)
