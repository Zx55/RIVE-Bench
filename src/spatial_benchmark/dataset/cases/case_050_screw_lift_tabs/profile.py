"""Private reviewed solution dependencies for the five input photographs."""

from spatial_benchmark.dataset.authoring.difficulty import (
    AliasWitness,
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "Impression wax in straight longitudinal jaws, with repeated tooth distances measured from its rule.",
        "Screw end face with separately open machined groove mouths and the same green locating pin.",
        "Overhead ring with the initial handle, inspected positive turn direction and four angular tab windows.",
        "A and B tab heights in a gauge sharing the parked brass tip height.",
        "C and D tab heights in the same gauge referenced to the parked brass tip.",
    ),
    steps=(
        Step(
            "lead",
            "B2",
            ("v1", "v2"),
            "Combine axial pitch and distinct groove count for the full-turn rise.",
            AliasWitness(
                "Treat two neighboring wax imprints as one full revolution.",
                "The resulting shallow sweep meets B and misses C.",
                "The end photograph shows three discrete groove mouths.",
            ),
        ),
        Step(
            "turn_windows",
            "B1",
            ("v3",),
            "Orient the rising half turn from the parked roller and register the signed angular tab windows.",
        ),
        Step(
            "vertical_chart",
            "I",
            ("v4", "v5"),
            "Read both edges of each tab relative to the stopped roller center at ruler zero.",
        ),
        Step(
            "swept_heights",
            "I",
            ("lead", "turn_windows"),
            "Transfer degree windows into continuous rising height bands for the finite roller.",
        ),
        Step(
            "contacts",
            "Q",
            ("swept_heights", "vertical_chart"),
            "Show a strict swept contact or exclude the full angular-height window for each mounted tab.",
        ),
    ),
    judgment=FinalJudgment(
        kind="interior_events",
        shortcut="Use a fixed projected arc or assume one axial groove.",
        witness="A and C intersect the angular and height windows, while the roller is already above B at its first admissible azimuth.",
        query_steps=("swept_heights",),
    ),
    query_level=4,
    source_positions=(1, 2, 3, 4, 5),
    packet_sha256="7d061f5d1a51c53f95afd30e77dc69478e7693e7268cecba1337d74c605883ae",
)
