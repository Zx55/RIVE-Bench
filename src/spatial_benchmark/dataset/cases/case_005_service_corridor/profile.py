"""Evidence profile for the frozen two-cart corridor originals."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "Yellow and blue badges next to the loop and T handles.",
        "Both handles and wheel edges from the reverse side.",
        "Stockroom throat and entrances to both branches.",
        "Copier, first turning floor, and transverse doorway.",
        "Narrow kitchen opening and the route toward the lift.",
        "Onward opening from the copy-room side into records.",
        "Both routes arriving at the same lift.",
        "Transverse doorway from the opposite turn patch.",
        "Dispatch floor and the turns off the shared throat.",
        "Common strips bounding both cart lengths.",
        "Records exit and the west lobby turn.",
        "Clear kitchenette floor from its entrance to the narrow opening.",
    ),
    steps=(
        Step(
            "carts",
            "B0",
            ("v1", "v2"),
            "Match the wheel-span bounds to badges by handles.",
        ),
        Step(
            "cart_envelopes",
            "I",
            ("carts", "v10"),
            "Use strip separation and wheel span to bound each cart's swept envelope.",
        ),
        Step(
            "throat",
            "B1",
            ("v3", "v9"),
            "Register the frontal throat to the overhead floor grid to orient both branch entries.",
        ),
        Step(
            "kitchen",
            "B1",
            ("throat", "v5", "v12"),
            "Orient the clear kitchen patches around the obligatory narrow opening.",
        ),
        Step(
            "copy",
            "B1",
            ("throat", "v4", "v6", "v8"),
            "Orient the two turn patches on opposite sides of the copy-room doorway.",
        ),
        Step(
            "lobby",
            "B1",
            ("kitchen", "copy", "v7", "v11"),
            "Place both registered approaches in the lift frame using the lobby turn and records jamb.",
        ),
        Step(
            "feasible",
            "Q",
            ("cart_envelopes", "kitchen", "copy", "lobby"),
            "Check complete swept paths through registered openings and turns, or an obligatory width cut.",
        ),
    ),
    query_level=4,
    interfaces=(
        "Stockroom throat",
        "Kitchenette entrance",
        "Kitchenette narrow opening",
        "Copy room entrance",
        "Copy room transverse doorway",
        "Onward opening into records",
        "Records exit",
        "Shared lift threshold",
    ),
    topology="Both alternative routes must be checked from the stockroom to the shared lift.",
    review_notes=(
        "The conservative turn has a 2 mm margin; record measurement burden separately.",
    ),
    packet_sha256="9f11cc12c91f3d7869abf4e406af8bed131eb840d11522d33c74a03f784cf1c8",
    judgment=FinalJudgment("feasibility"),
)
