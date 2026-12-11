"""Structural profile of roof stair cores."""

from spatial_benchmark.dataset.authoring.difficulty import DifficultyProfile, Step

PROFILE = DifficultyProfile(
    packet_sha256="30e2daf12cb6c1379b3e8c28e1174bb53e7fc3ae1e51ef199022ff2b7e4bf2a8",
    sources=(
        "The lower landings show which striped flights leave the connected blue floor.",
        "The intermediate landings show which two flight ends meet on each continuous deck.",
        "The roof photograph binds every plain flight to its marked destination.",
    ),
    steps=(
        Step(
            "departure",
            "I",
            ("v1",),
            "Find striped flights whose first tread is accessible from the continuous blue floor.",
        ),
        Step(
            "contact",
            "B1",
            ("departure", "v2"),
            "Match those arrivals to the genuinely continuous intermediate platforms, distinguishing raised neighboring flights.",
        ),
        Step(
            "terminals",
            "B1",
            ("contact", "v3"),
            "Follow the qualifying plain flight to its upper terminal.",
        ),
        Step(
            "answer",
            "Q",
            ("terminals",),
            "Select the exits reachable by the two specified flights.",
        ),
    ),
    query_level=4,
    interfaces=("lower entry", "intermediate landing", "roof exits"),
    topology="The first two striped departures have a shared walkable deck with the correct plain continuations. C leaves a detached starting deck and D has a vertical gap at the middle landing.",
    source_positions=(1, 2, 3),
)
