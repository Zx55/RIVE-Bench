"""The reviewed source-only geometric inference and final judgment."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    packet_sha256="6464196222dc5b3a53b4f85faa329d1dd14f67921c59303e837c022c4088a296",
    sources=(
        "The four trajectories have independently marked start, stop and floor lateral coordinates.",
        "The left silver face has only the marked finite span.",
        "The right panel and the common true green tag fix the second reflected image and tag mount.",
    ),
    steps=(
        Step(
            "reflections",
            "I",
            ("v2", "v3"),
            "Recover the two virtual tag positions at the distinct mirror planes.",
        ),
        Step(
            "windows",
            "J",
            ("reflections", "v1"),
            "Transfer both pairs of silver endpoints back to each walk rail.",
        ),
        Step(
            "verdict",
            "Q",
            ("windows", "v1"),
            "Test the entire walk including any interior gap between the two visibility windows.",
        ),
    ),
    query_level=4,
    interfaces=("west silver face", "east silver face"),
    source_positions=(2, 3, 4),
    judgment=FinalJudgment(
        kind="interior_events",
        shortcut="Checking visibility only at the two ends of each walk.",
        witness="A starts in the left-only range and finishes in the right-only range, with overlapping visibility windows. C also sees the tag at both ends, but crosses a blind interval from 11/3 to 6. Testing endpoints returns ABCD while continuous coverage returns ABD. Shortening the left panel creates a gap for A and changes the key to BD.",
    ),
)
