"""Private structural profile from the sufficient native originals."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    packet_sha256="593f6326b3b0920e54bd0c96cdff25cd31c84d0cd0a8a5e8bbe2f143a62be086",
    sources=(
        "River staff and wet line at the lower bank during high water.",
        "Dry-season overhead gravel berm network using unmistakable side slots and boulders to preserve all bar correspondences.",
        "Dry-season low bank panorama shows the intermediate basin in each gravel berm with the same height datum.",
    ),
    steps=(
        Step(
            "water",
            "I",
            ("v1",),
            "Transfer the shown level to the pinned terrain datum.",
        ),
        Step(
            "berms",
            "J",
            ("v2", "v3"),
            "Register each low usable crest to its bank-to-bank path.",
        ),
        Step(
            "query",
            "Q",
            ("water", "berms"),
            "Find every dry path in the connected component of the striped rock.",
        ),
    ),
    query_level=3,
    source_positions=(1, 3, 4),
    interfaces=("berm from S to A", "berm from A to C", "berm from C to D"),
    topology="A level river fills the channels around the berms. Each narrow gravel berm has an exposed longitudinal low section, measured at its highest usable cross-path position. Each labeled high pad is dry in both worlds. No access around the berm ends.",
    judgment=FinalJudgment(
        "interior_events",
        "Keep every path whose endpoints are on high gravel bars.",
        "Shortcut gives ABCD while the verified key is ACD.",
    ),
)
