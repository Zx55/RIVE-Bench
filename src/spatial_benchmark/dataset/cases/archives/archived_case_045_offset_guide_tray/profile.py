"""The inspected locator and side-grip height compose before the partition test."""

from spatial_benchmark.dataset.authoring.difficulty import (
    AliasWitness,
    DifficultyProfile,
    Step,
)

PROFILE = DifficultyProfile(
    packet_sha256="32dd6fbbd4094a09a4550e2b2bed81aeb9df97894a1904075a964cd51faa60de",
    sources=(
        "The underside reveals which red indicator belongs with the brass rail foot.",
        "The upright side exposes the handgrip and the same small red indicator.",
        "The partition shows the brass notch, matching lower datum and four knot centers.",
    ),
    steps=(
        Step(
            "offset",
            "B2",
            ("v1", "v2"),
            "Transfer the grip offset from the red case datum to the brass rail key.",
            AliasWitness(
                "Use the next index with the similar red knob.",
                "The shifted envelope hits A instead.",
                "The underside reveals the clamp and stem of the actual red index fixed to the brass-key tray.",
            ),
        ),
        Step(
            "frame",
            "B1",
            ("offset", "v3"),
            "Place the keyed grip across the channel and carry its observed height into the partition's elevation.",
        ),
        Step(
            "query",
            "Q",
            ("frame", "v3"),
            "Test each marked knot center against the swept grip envelope.",
        ),
    ),
    query_level=2,
    source_positions=(1, 2, 4),
)
