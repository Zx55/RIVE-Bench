"""Evidence profile for the frozen reed patio originals."""

from spatial_benchmark.dataset.authoring.difficulty import DifficultyProfile, Step

PROFILE = DifficultyProfile(
    sources=(
        "Empty exposed shelf range to the left of the reed panel and turquoise studs.",
        "Empty exposed shelf range to the right and the corresponding stud row.",
        "Lettered pad centers and the continuing teal and rust tile lines.",
    ),
    steps=(
        Step(
            "shared_grid",
            "B0",
            ("v1", "v2", "v3"),
            "Use the continuing tile lines as the common chart.",
        ),
        Step(
            "left_bound",
            "I",
            ("v1", "shared_grid"),
            "Extend the left occluding edge to the support line.",
        ),
        Step(
            "right_bound",
            "I",
            ("v2", "shared_grid"),
            "Extend the right occluding edge to the support line.",
        ),
        Step(
            "shelf_interval",
            "J",
            ("left_bound", "right_bound"),
            "Intersect the two nonvisibility bounds on the hidden pot center.",
        ),
        Step(
            "nearest",
            "Q",
            ("shelf_interval", "v3"),
            "Find the pad nearest throughout the admitted interval.",
        ),
    ),
    query_level=1,
    review_notes=(
        "The equally offset pad row makes this a single nearest-center comparison.",
    ),
    packet_sha256="0aed9a85e28ca46a96424f6073d4976cea8a9141c672ff0507535de408defece",
)
