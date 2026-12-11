"""Private source graph and observation roles."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "The keyed block fixes the reversal position. Outward travel is one track unit per time tick; the forward-to-reverse sample fixes the slower return time per unit.",
        "The finite bay starts and ends are independent of each camera's enable time.",
        "The installed cam interval for each camera is on the common drive-time scale.",
        "The physical cutoff independently clips all late return exposures.",
    ),
    steps=(
        Step(
            "drive",
            "I",
            ("v1",),
            "Read the active reversal stop and drive ratio, and recover the piecewise time-position relation.",
        ),
        Step(
            "events",
            "I",
            ("drive", "v2"),
            "Map both bay edges into outward and return dwell windows.",
        ),
        Step(
            "bounded",
            "J",
            ("events", "v3"),
            "Intersect both independent dwell windows with that camera's enable interval.",
        ),
        Step(
            "cutoff",
            "J",
            ("bounded", "v4"),
            "Clip all intervals at the separate shutdown and require two positive durations.",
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
        "Installed trolley drum and reverse block",
        "Four camera bays along one guide",
        "Camera enable cams",
    ),
    packet_sha256="c5e200b64fea78e1029d76e1de2d5bedb573cf71ebd3e9ba6a66d8535f522b93",
    source_positions=(2, 3, 4, 5),
    judgment=FinalJudgment(
        kind="interior_events",
        shortcut="return exposure only",
        witness="Return exposure alone yields AC; checking both passes yields C.",
        query_steps=(),
    ),
)
