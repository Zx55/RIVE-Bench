"""Evidence profile for the frozen library sorter originals."""

from spatial_benchmark.dataset.authoring.difficulty import DifficultyProfile, Step

PROFILE = DifficultyProfile(
    sources=(
        "Three cut-coded stop caps; the single brass band and paired pale bands on the cover.",
        "Empty backplate at the one-cut stop as seen through the side slot.",
        "Empty backplate at the three-cut stop from the opposite inspection position.",
        "Colored tray mouths and both fixed end bands as seen from the rear.",
    ),
    steps=(
        Step(
            "visible_stops",
            "B0",
            ("v1", "v2", "v3"),
            "Match the inspected stops to their caps using the number of cuts.",
        ),
        Step(
            "occupied_stop",
            "J",
            ("visible_stops", "v2", "v3"),
            "Use both empty witnesses to exclude the two end stops and locate the tab.",
        ),
        Step(
            "rear_drop_position",
            "B1",
            ("occupied_stop", "v1", "v4"),
            "Transfer the occupied stop into the reversed frame keyed by the end bands.",
        ),
        Step(
            "receiving_mouth",
            "Q",
            ("rear_drop_position", "v4"),
            "Identify which opening contains the vertical drop point.",
        ),
    ),
    query_level=1,
    packet_sha256="9fdd6e344f7ad54e798aded20368b22d32f96e41cfe3009aa7e46e00c615c475",
)
