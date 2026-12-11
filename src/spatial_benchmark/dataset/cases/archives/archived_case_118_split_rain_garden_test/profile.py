"""Private evidence profile for the reviewed packet."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    packet_sha256="a43d1b55866be3c798f880cc95f38fb72f4bbe4f8ba99a7a1102c05a95ec6454",
    sources=(
        "Open well face, actual fitted elbow, marked closed port and pictured waterline.",
        "Dry front section of two raised beds and pad heights. Continuation of each colored low port and common datum.",
    ),
    steps=(
        Step(
            "state",
            "I",
            ("v1", "v2"),
            "Bind the fitted low connection to its receiving bed",
        ),
        Step(
            "query",
            "Q",
            ("state",),
            "Compare that bed’s pad elevations with the shown surface",
        ),
    ),
    query_level=1,
    source_positions=(1, 3),
    topology="Only the selected outlet is in hydraulic communication below the held surface. Bed walls and separator are above water. Diagram illustrates the dry ground relief rather than an oracle with the wet outcome.",
    judgment=FinalJudgment({1: "local", 2: "feasibility", 3: "interior_events"}[1]),
)
