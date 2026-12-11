"""Evidence profile for the frozen pond grating originals."""

from spatial_benchmark.dataset.authoring.difficulty import DifficultyProfile, Step

PROFILE = DifficultyProfile(
    sources=(
        "Yellow disk seen through water and red corners of the known surface square.",
        "Staff lines at the water surface and floor and the meter scale.",
        "Separated Parked and Service stops on the grating guide.",
        "Parked hatch boundaries and the unchanged surface square marks.",
    ),
    steps=(
        Step(
            "pond_frame",
            "B0",
            ("v1", "v4"),
            "Match the fixed red marks to share the longitudinal and transverse pond chart.",
        ),
        Step(
            "surface_ray",
            "I",
            ("pond_frame", "v1"),
            "Recover the surface entry and signed incident direction from the foreshortened square.",
        ),
        Step(
            "disk_position",
            "I",
            ("surface_ray", "v2"),
            "Apply refraction and the observed depth to recover the submerged floor point.",
        ),
        Step(
            "working_hatches",
            "I",
            ("pond_frame", "v3", "v4"),
            "Translate each parked hatch by the measured stop separation.",
        ),
        Step(
            "above_disk",
            "Q",
            ("disk_position", "working_hatches"),
            "Check strict containment of the disk center in the translated plan openings.",
        ),
    ),
    query_level=1,
    review_notes=(
        "Extending the air ray straight through instead selects C within the reviewed nominal pixel bounds.",
    ),
    packet_sha256="95bf6a719145ed66f69d3e3013c49fe463cca08d0dfad1df66aeaa67d9728545",
)
