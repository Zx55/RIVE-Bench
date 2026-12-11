"""Shortest supported source-only geometry."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    packet_sha256="cce3f51c910ffac565ca214bfd35bf46d149d74d4b43a6f1febb612e5983319e",
    sources=(
        "The installed eyepiece datum and gauge width identify a common projection plane.",
        "A separate registered window has finite jambs and an interior blocker.",
        "The first banner mount survey provides the depths and transverse positions of A and B.",
        "The second banner mount survey provides C and D.",
    ),
    steps=(
        Step(
            "opening",
            "I",
            ("v1", "v2"),
            "Project the calibrated opening and opaque insert onto the gauge plane.",
        ),
        Step(
            "banners",
            "I",
            ("v1", "v3", "v4"),
            "Project each independently mounted banner's two endpoints using its own distances.",
        ),
        Step(
            "clip",
            "J",
            ("opening", "banners"),
            "Clip the projected spans to both unoccluded bands and combine the surviving widths.",
        ),
        Step(
            "verdict",
            "Q",
            ("clip", "v1"),
            "Compare the resulting sum against the displaced gauge width.",
        ),
    ),
    query_level=4,
    judgment=FinalJudgment("feasibility", shortcut="", witness=""),
    interfaces=("partition and insert", "gauge projection plane"),
    source_positions=(1, 3, 4, 5),
)
