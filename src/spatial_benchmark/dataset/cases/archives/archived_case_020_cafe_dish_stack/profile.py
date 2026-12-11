"""Evidence graph for the dish carrier's alternate seating heights."""

from spatial_benchmark.dataset.authoring.difficulty import DifficultyProfile, Step


PROFILE = DifficultyProfile(
    sources=(
        "The underside shows both offset feet and the fixed red grip.",
        "The receiver plan shows the positions of four pairs of slot patterns and the back ledge.",
        "A shared front view shows the rim and well-floor heights, the carrier height and the serving ledge.",
    ),
    steps=(
        Step(
            "register",
            "B1",
            ("v1", "v2", "v3"),
            "Register the red-grip end of the carrier away from the ledge and relate the overhead dimensions through the common object widths.",
        ),
        Step(
            "seats",
            "I",
            ("register",),
            "Find which pairs of feet clear the side-rail slots and seat on the lower floors.",
        ),
        Step(
            "height",
            "Q",
            ("seats", "v3"),
            "Rank the completed stack heights against the serving ledge using the carrier's full height and each actual support level.",
        ),
    ),
    query_level=2,
    source_positions=(1, 3, 4),
    packet_sha256="3617c0a34c440fb024cb0786bc0128ba855b8c428e2ab08491627c1b530d55d6",
    review_notes=(
        "The red grip is indexed to the same side in the feet and receiver plans.",
        "The burgundy rim is the tallest and gives the wrong answer when seating depth is ignored.",
        "The shallow seats support both ends of both runners on coplanar rails.",
    ),
)
