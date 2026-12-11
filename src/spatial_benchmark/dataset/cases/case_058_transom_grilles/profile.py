"""Evidence structure for registered intersection and clear component decisions."""

from spatial_benchmark.dataset.authoring.difficulty import (
    AliasWitness,
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "Copper opening chart with the fixed lettered bays and one-hole key.",
        "Unlabeled three-row green aperture chart and loose two-hole key.",
        "Shared upright header and end stops exposing the fitted rear plate's side key.",
        "Both upper target ring pairs on the common front chart.",
        "Both lower target ring pairs on the common front chart.",
        "Fitted brass pin engaging the lower of two marked row detents.",
    ),
    steps=(
        Step(
            "front_frame",
            "B1",
            ("v1", "v4", "v5"),
            "Bind the four surveyed ring pairs to the fixed front chart and lettered bays.",
        ),
        Step(
            "green_facing",
            "B2",
            ("v2", "v3"),
            "Determine the seated rear face and horizontal reversal.",
            AliasWitness(
                "The other face can seat upright at either height.",
                "At the same detent the wrong facing gives A, B and C.",
                "The same two-hole green key moves from left to right.",
                True,
            ),
        ),
        Step(
            "green_rows",
            "B2",
            ("v2", "v6"),
            "Identify the fitted pair of adjacent rear rows from the engaged detent.",
            AliasWitness(
                "The manufactured plate can engage the upper detent with the same facing.",
                "That stop changes the answer to B and C.",
                "The separate close-up shows the brass pin in the lower stop.",
                True,
            ),
        ),
        Step(
            "common_aperture",
            "J",
            ("front_frame", "green_facing", "green_rows"),
            "Register both plates and take their common aperture over the transom.",
        ),
        Step(
            "clear_components",
            "I",
            ("common_aperture",),
            "Trace common runs past the identical ring-local branches.",
        ),
        Step(
            "ring_connectivity",
            "Q",
            ("clear_components",),
            "Check whether both centers are in the same clear region for each pair.",
        ),
    ),
    judgment=FinalJudgment("feasibility"),
    query_level=3,
    interfaces=(
        "front frame to ring surveys",
        "loose rear plate to masked header",
        "rear slide to installed frame",
    ),
    packet_sha256="45624461ea6bc1e4956129ff054657803c7ecf19059ca651958af67dc2386fdf",
    source_positions=(1, 2, 3, 4, 5, 6),
)
