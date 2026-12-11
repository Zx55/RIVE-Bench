"""Evidence profile for the frozen bakery transfer originals."""

from spatial_benchmark.dataset.authoring.difficulty import DifficultyProfile, Step

PROFILE = DifficultyProfile(
    sources=(
        "Yellow sled, intake lane order, and the green end rail.",
        "Four gates in reversed order from the green rail and the fixed frame bolts.",
        "Colored receiving mouths, outer frame, and unchanged corner bolts.",
    ),
    steps=(
        Step(
            "selected_gate",
            "B1",
            ("v1", "v2"),
            "Preserve lane order from the green rail in the reversed gate view.",
        ),
        Step(
            "drop_point",
            "B1",
            ("selected_gate", "v2", "v3"),
            "Use the permanent frame and corner bolts to map the gate center to the tub plane.",
        ),
        Step(
            "catch",
            "Q",
            ("drop_point", "v3"),
            "Select the mouth clearing the dropped sphere's full cross section in plan.",
        ),
    ),
    query_level=1,
    review_notes=("The red and blue mouths overlap in lateral coordinate alone.",),
    packet_sha256="135b22a40217133524e168b0f5a1ff4efe4df90eeda959f983cdeb678be24985",
)
