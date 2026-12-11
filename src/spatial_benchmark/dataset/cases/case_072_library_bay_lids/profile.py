"""Evidence and geometric dependency graph for the library storage bench."""

from spatial_benchmark.dataset.authoring.difficulty import DifficultyProfile, Step


PROFILE = DifficultyProfile(
    sources=(
        "The aisle photo shows a lid notch along the front edge and the object arrangement atop the runner.",
        "The reverse photo shows the other lid notch, the same runner and items, and the bookcase end at image right.",
    ),
    steps=(
        Step(
            "frame",
            "B1",
            ("v1", "v2"),
            "Orient the two photographs in the common left-to-right frame using the tall bookcase end and the opposite chamfered end.",
        ),
        Step(
            "seam",
            "I",
            ("frame",),
            "Join the notch in the front lid band to the rear notch along a line across the covered seat.",
        ),
        Step(
            "overlap",
            "Q",
            ("seam", "v1", "v2"),
            "Check which item has part of its footprint on each side of the line.",
        ),
    ),
    source_positions=(1, 3),
    query_level=1,
    packet_sha256="ec9d04667dbd10c442fcf1cafb539bda7c80ca2c3b226a1561264d54bf7113cd",
    review_notes=(
        "The close cabinet view shows joints below the continuous upper rim and provides no seam endpoint.",
        "Carrying either endpoint straight across by itself lands under a different item.",
        "A generic centered seam under the bench or runner would bridge the blue tin.",
    ),
)
