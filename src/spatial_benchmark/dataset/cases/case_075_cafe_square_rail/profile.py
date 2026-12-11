"""Structural profile for the drawn circle and finite footprints."""

from spatial_benchmark.dataset.authoring.difficulty import (
    AliasWitness,
    DifficultyProfile,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "The brass stud lies on the mounted bracket and at its crossing with a pale pavement band.",
        "The planted round socket lies on the pale pavement band under the north cover, one row from the rival socket position.",
        "The square plan registers both ground photographs, the cover axes and all four tabletop footprints.",
    ),
    steps=(
        Step(
            "tangent_normal",
            "B1",
            ("v1", "v3"),
            "Register the stud and the perpendicular to the mounted bracket in the square's frame.",
        ),
        Step(
            "socket_row",
            "B2",
            ("v2", "v3"),
            "Locate the socket on the pale row one interval south of the nearest competing row.",
            AliasWitness(
                "The round socket could be one row farther north beneath the same opaque canopy.",
                "That larger circle cuts the yellow table and clears the red table.",
                "The north source shows the socket centered on the pale seam.",
            ),
        ),
        Step(
            "circle_center",
            "J",
            ("tangent_normal", "socket_row"),
            "Intersect the normal line with the equal-distance line for the stud and socket.",
        ),
        Step(
            "radius",
            "I",
            ("circle_center", "tangent_normal"),
            "Use the radius from the center to the brass stud.",
        ),
        Step(
            "full_footprints",
            "Q",
            ("radius", "v3"),
            "Check the nearest and farthest points of each rectangle against the radius.",
        ),
    ),
    query_level=2,
    source_positions=(1, 3, 4),
    packet_sha256="1f6c6046712720ed5e8853f0ad58d75f50536dfa93af235ac4e1675d8e21bb88",
)
