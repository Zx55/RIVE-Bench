"""Shortest reviewed inference from the sufficient originals."""

from spatial_benchmark.dataset.authoring.difficulty import (
    AliasWitness,
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "The marked calibration slab establishes the sprayed area relative to the origin.",
        "The nursery overview registers the full extents of all four trays to identical floor stripes.",
        "The side exposes the connected supply under the operating shelf.",
    ),
    steps=(
        Step(
            "fit",
            "B2",
            ("v2", "v3"),
            "Bind the operating supply to the correct same-pattern ground origin.",
            alias=AliasWitness(
                "The two shelf mounts have matching footprints.",
                "Choosing the inactive origin predicts BD.",
                "The service-side feed joins only the left shelf.",
            ),
        ),
        Step(
            "transfer",
            "J",
            ("v1", "fit"),
            "Transfer the calibration boundary to the same coordinates as the actual tray footprints.",
        ),
        Step(
            "answer",
            "Q",
            ("transfer",),
            "Test each candidate under the stated geometric rule.",
        ),
    ),
    query_level=2,
    interfaces=("calibration slab", "floor alignment", "shelf connection"),
    judgment=FinalJudgment("feasibility"),
    packet_sha256="aa4c93b96b5e40178caf1b6a878c82dbd60285df647f07115131b876fba6809d",
    source_positions=(1, 2, 3),
)
