"""Private difficulty profile for the registered full sweep."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    packet_sha256="e11fff126e8acf3fc62fb82f85730a3e8870c3614f82c049b4c022b098fb857b",
    sources=(
        "The keyed pin and red front strip identify the asymmetric crate footprint.",
        "The four floor arrows and the bench establish each loaded heading and lateral clearance.",
        "The fitted drive's single open groove fixes which quarter is swept.",
    ),
    steps=(
        Step(
            "crate", "B1", ("v1",), "Recover the body footprint around the pinned axis."
        ),
        Step(
            "stations",
            "B1",
            ("crate", "v2"),
            "Attach the footprint to each keyed loading heading and bench gap.",
        ),
        Step(
            "quarter",
            "I",
            ("v3",),
            "Recover the signed quarter from the installed stops and housing.",
        ),
        Step(
            "seated",
            "J",
            ("stations", "quarter"),
            "Recover each occupied signed quadrant and the matching gap.",
        ),
        Step(
            "clear",
            "Q",
            ("seated",),
            "Compare the maximum support through the whole permitted quarter.",
        ),
    ),
    query_level=4,
    judgment=FinalJudgment(
        kind="interior_events",
        shortcut="Check only the two pictured limit orientations.",
        witness="Station B clears both limits, but the fixed diagonal support exceeds the gap at its interior maximizing angle.",
    ),
    interfaces=("crate to keyed drive", "receiver to bench"),
    source_positions=(1, 2, 4),
)
