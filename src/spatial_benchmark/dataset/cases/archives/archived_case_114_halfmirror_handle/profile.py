"""Private profile for separating simultaneous transmitted and reflected light."""

from spatial_benchmark.dataset.authoring.difficulty import (
    AliasWitness,
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "Half-silvered panel shows the blue handle and a transmitted brass fixture in one frame.",
        "Preparation close-up establishes the single asymmetric stamp on the blue handle.",
        "Floor survey shows two registered handle peg positions, pane datum and four mat centers.",
    ),
    steps=(
        Step(
            "leg",
            "B2",
            ("v1", "v2"),
            "Bind the blue handle to its actual optical leg.",
            AliasWitness(
                "The handle is on the far mount and seen through the pane.",
                "Choose B instead of A.",
                "The handle stamp is reversed against the preparation view.",
            ),
        ),
        Step(
            "near",
            "Q",
            ("leg", "v3"),
            "Compare the floor distances around the selected peg.",
        ),
    ),
    query_level=1,
    source_positions=(1, 2, 3),
    packet_sha256="fa8dad2de24ede079d11be540d90cc1052e2aff2b61a46355d60a06185c47b19",
    judgment=FinalJudgment("local"),
)
