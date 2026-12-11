"""Shortest calibrated solution graph for the geared pull-out trays."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    packet_sha256="ba6467eef7be8eb9ebbfd2c679d2cb1daf077bc9adde7d1708c0d156d11978ff",
    sources=(
        "The two racks contact 24- and 12-tooth pinions keyed to the same axle on the working drive.",
        "The four tray lanes show each start-to-flag distance on the shared-pitch rails.",
        "The keyed amber guide fixes the pull stroke.",
        "The installed clutch shows the detent and the teal pinion used after transfer.",
    ),
    steps=(
        Step(
            "drive",
            "I",
            ("v1",),
            "The two racks contact 24- and 12-tooth pinions keyed to the same axle on the working drive.",
        ),
        Step(
            "positions",
            "B1",
            ("v1", "v2"),
            "The four tray lanes show each start-to-flag distance on the shared-pitch rails.",
        ),
        Step("limit", "I", ("v3",), "The keyed amber guide fixes the pull stroke."),
        Step(
            "state",
            "J",
            ("drive", "positions", "limit", "v4"),
            "Integrate both installed drive ratios through the observed transfer in the common amber frame.",
        ),
        Step(
            "answer",
            "Q",
            ("state",),
            "Recover the signed rack advances, then order both first contact events against the common stop.",
        ),
    ),
    query_level=4,
    interfaces=("keyed drive", "transfer clutch", "paired lanes", "pull limit"),
    judgment=FinalJudgment(
        kind="interior_events",
        shortcut="Continue the initial 2:1 drive throughout the pull.",
        witness="The constant-ratio shortcut gives AD. The observed transfer delays teal past amber in A, leaving D.",
    ),
    source_positions=(2, 3, 4, 5),
)
