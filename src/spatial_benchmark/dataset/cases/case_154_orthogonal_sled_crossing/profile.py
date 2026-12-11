"""Private source graph and observation roles."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "Timing marks give each sled's speed and the second sled's startup delay.",
        "Separate signed start and crossing marks give each guide's travel distance.",
        "The half-length gauge and common stop give the occupied span and live time window.",
        "The first guide's fitted cam gives a single forward trip coordinate and a dwell.",
    ),
    steps=(
        Step(
            "drive",
            "I",
            ("v1", "v2"),
            "Bind each sled to its rate and its local start and crossing coordinates.",
        ),
        Step(
            "pause",
            "I",
            ("v2", "v4"),
            "Determine which starting positions encounter the fitted trip cam before occupying the crossing.",
        ),
        Step(
            "occupancy",
            "J",
            ("drive", "pause", "v3"),
            "Recover each continuous nose-to-tail crossing interval in the shared time frame.",
        ),
        Step(
            "verdict",
            "Q",
            ("occupancy", "v3"),
            "Intersect both occupied intervals with the live drive window and test positive duration.",
        ),
    ),
    query_level=4,
    interfaces=(
        "Orthogonal indexed drive sample",
        "Crossed sled guides and their starts",
        "Sled half-length and master stop",
        "Fitted first guide trip cam",
    ),
    packet_sha256="4ecf10817f0d28f10bce4e4051932618d40025c59c993a49d07319354f837ed1",
    source_positions=(2, 3, 4, 5),
    judgment=FinalJudgment(
        kind="interior_events",
        shortcut="Use the constant-speed arrivals and ignore the intervening cam hold.",
        witness="The bypassed intervals give BD. The tripped four-tick hold removes B and admits C, giving CD.",
        query_steps=(),
    ),
)
