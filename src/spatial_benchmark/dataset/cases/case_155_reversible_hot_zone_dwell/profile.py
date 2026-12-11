"""Private source graph and observation roles."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "The hard stop, stationary dwell and both keyed return drives are calibrated on the mechanism survey.",
        "Each heater's active finite span is on the carriage station ruler.",
        "The separate power contacts set the enabled interval for each heater.",
        "The comparison timer is separate from movement or power windows.",
        "The installed carriage yoke engages a specific key, which matches only one of the calibrated drives.",
    ),
    steps=(
        Step(
            "drive",
            "B1",
            ("v1", "v5"),
            "Match the engaged coupler to its calibrated return branch and recover the out-and-back motion law.",
        ),
        Step(
            "events",
            "I",
            ("drive", "v2"),
            "Recover separate spatial heater spans and convert the two visits to disjoint times.",
        ),
        Step(
            "bounded",
            "J",
            ("events", "v3"),
            "Clip each visit by its power window independently, including the shifted return.",
        ),
        Step(
            "cutoff",
            "J",
            ("bounded", "v4"),
            "Add the disconnected effective intervals and apply the dose threshold.",
        ),
        Step(
            "verdict",
            "Q",
            ("cutoff",),
            "Return exactly the stations that satisfy the checked temporal criterion.",
        ),
    ),
    query_level=4,
    interfaces=(
        "Reversing carriage and hard stop",
        "Heater bodies on the shared carriage guide",
        "Power cam windows",
    ),
    packet_sha256="c936fad93cd5be8830bc057fbb26b7157364fe2f314cee35c16f74f66793c92d",
    source_positions=(1, 2, 4, 5, 6),
    judgment=FinalJudgment(
        kind="interior_events",
        shortcut="count traversal time without power",
        witness="Full traversal time gives AD at the engaged speed; powered dwell gives A.",
        query_steps=(),
    ),
)
