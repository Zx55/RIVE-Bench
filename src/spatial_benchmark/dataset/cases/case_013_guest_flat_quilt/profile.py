"""Evidence profile for the frozen guest-flat quilt originals."""

from spatial_benchmark.dataset.authoring.difficulty import (
    AliasWitness,
    DifficultyProfile,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "Visible red patch and the dark pull in the flat quilt chart.",
        "First fold's hinge and the width half still resting on the board.",
        "Second fold's hinge, resting length half, and the rotated marked board.",
        "Covered tray traveling above the striped runner.",
        "Both parked covers, runner endpoints, front pulls, and rear hinges.",
        "Lettered upper slat outlines and upper-plane fasteners.",
        "Lettered lower slat outlines and lower-plane fasteners.",
    ),
    steps=(
        Step(
            "first_fold",
            "I",
            ("v1", "v2"),
            "Carry the material point through the first visible half-fold and recentering.",
        ),
        Step(
            "second_chart",
            "B1",
            ("v2", "v3"),
            "Align the turned board using its marked end.",
        ),
        Step(
            "second_fold",
            "I",
            ("first_fold", "second_chart", "v3"),
            "Carry the point through the second fold and recenter it in the tray.",
        ),
        Step(
            "receiving_bay",
            "B2",
            ("v4", "v5"),
            "Associate the loaded tray with one of the two receiving chests.",
            alias=AliasWitness(
                alternative="Send the covered tray to the chest on the other runner.",
                effect="The matched alternative intersects A and C instead of D alone.",
                decisive_cue="The covered tray sits over the striped runner, which ends at the left chest.",
            ),
        ),
        Step(
            "docked_heading",
            "B1",
            ("receiving_bay", "v4", "v5"),
            "Use pull and hinges to keep the signed installed heading.",
        ),
        Step(
            "slat_frames",
            "B0",
            ("v5", "v6", "v7"),
            "Identify each receiving chest and the registered footprint chart in both layer views.",
        ),
        Step(
            "installed_point",
            "I",
            ("second_fold", "docked_heading", "slat_frames"),
            "Transport the folded point into the vertical projection chart of the installed chest.",
        ),
        Step(
            "slats_below",
            "Q",
            ("installed_point", "v6", "v7"),
            "Check each slat footprint against the same vertical line, including gaps.",
        ),
    ),
    query_level=1,
    interfaces=("Hall runner to the receiving linen bay",),
    review_notes=(
        "The rooms housing the two fold stations do not need geometric registration.",
        "The upper and lower views independently locate footprints for the same vertical projection predicate.",
    ),
    packet_sha256="d06bffe910653f91feaf2fdf65e6eedc0c6231e992cc70a3d34c4b3eac89d0d4",
)
