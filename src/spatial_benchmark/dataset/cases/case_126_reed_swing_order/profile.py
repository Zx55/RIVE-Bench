"""Profile of event order along the physically constrained rotary sweep."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    packet_sha256="1d36baf2cf2b894ee7d73745529ee8729ebefea1160f33566c24fe9d329099d8",
    sources=(
        "The installed arm sets peg radius, start, rotation direction and stop.",
        "The first two fixture plates locate each red and blue reed and both its radial bounds.",
        "The other two fixture plates preserve the same angular zero and radial scale.",
    ),
    steps=(
        Step(
            "shaft",
            "B1",
            ("v1", "v2", "v3"),
            "Register the installed striker to each indexed cassette.",
        ),
        Step(
            "arc",
            "I",
            ("shaft",),
            "Infer the reachable peg arc and its direction from the actual arm and hard stop.",
        ),
        Step(
            "contacts",
            "J",
            ("arc", "v2", "v3"),
            "Associate each finite radial reed with its eligible contact on the arc.",
        ),
        Step(
            "query",
            "Q",
            ("contacts",),
            "Compare the first reachable red and blue events in stopping order.",
        ),
    ),
    query_level=4,
    judgment=FinalJudgment(
        kind="interior_events",
        shortcut="Compare the marks in printed angle order or assume every near-side red reed is reached.",
        witness="The first B red reed is too short to be reached. The actual first B red touch follows its blue touch.",
    ),
    interfaces=("arm and radial peg", "reed cassette"),
    source_positions=(1, 2, 3),
)
