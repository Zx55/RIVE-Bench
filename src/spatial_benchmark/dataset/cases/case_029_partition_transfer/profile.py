"""Evidence profile for the frozen partition transfer originals."""

from spatial_benchmark.dataset.authoring.difficulty import DifficultyProfile, Step

PROFILE = DifficultyProfile(
    sources=(
        "Orange marker and the pattern of gaps between the front pier faces.",
        "The same pier span pattern in reversed order and the colored plate centers.",
    ),
    steps=(
        Step(
            "reversed_piers",
            "B1",
            ("v1", "v2"),
            "Match the unequal gaps with their pier order reversed on the opposite face.",
        ),
        Step(
            "marker_projection",
            "I",
            ("reversed_piers", "v1"),
            "Carry the observed marker offset along the common span through the wall normal.",
        ),
        Step(
            "nearest_plate",
            "Q",
            ("marker_projection", "v2"),
            "Compare along-wall distances to the four plate centers.",
        ),
    ),
    query_level=1,
    interfaces=("Front and rear faces of the surveyed partition",),
    review_notes=(
        "The distinctive gap ratio keys the span; the reconstruction still has to reverse its order.",
    ),
    packet_sha256="3adb67261ff09ea1a7914f18a3b39f532fa621f64778482b1ea7c65ff41e5e22",
)
