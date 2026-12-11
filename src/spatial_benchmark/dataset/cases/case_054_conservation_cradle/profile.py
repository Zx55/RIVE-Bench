"""Private structural profile for the original-only cradle packet."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    Step,
    score_profile,
)

PROFILE = DifficultyProfile(
    sources=(
        "The west permanent roller axle, clipped corner and ruled transverse datum.",
        "The south permanent roller axle and south edge keyed by the two-stud bar.",
        "The fixed east and north roller heads on both keyed A/B templates.",
        "The fixed east and north roller heads on both keyed C/D templates.",
    ),
    steps=(
        Step(
            "west_frame",
            "B1",
            ("v1", "v3", "v4"),
            "Register the west contact ordinate with the east ordinates of the matching template in each assembly.",
        ),
        Step(
            "south_frame",
            "B1",
            ("v2", "v3", "v4"),
            "Register the south contact abscissa with the north abscissae in the matching templates.",
        ),
        Step(
            "west_east_constraints",
            "I",
            ("west_frame",),
            "Derive the angular sign each opposing east/west pair permits when horizontal drift is free.",
        ),
        Step(
            "south_north_constraints",
            "I",
            ("south_frame",),
            "Derive the angular sign each opposing north/south pair permits when vertical drift is free.",
        ),
        Step(
            "angular_mobility",
            "J",
            ("west_east_constraints", "south_north_constraints"),
            "Determine the common rotation sense, or force zero rotation when the two senses conflict.",
        ),
        Step(
            "feasible_twist",
            "Q",
            ("angular_mobility",),
            "Determine which assemblies also forbid every initial translation, with both slide and rotation allowed.",
        ),
    ),
    query_level=2,
    source_positions=(1, 2, 3, 4),
    packet_sha256="22737045e86f7b10757f93e7ec87f4b663e987ce467a6063bcbdb69af36d25dd",
    review_notes=(
        "Every fixture has the same positive count of tangent pads.",
        "A fixed-axis spin introduces a shortcut that would incorrectly call every choice immobile.",
    ),
)

if __name__ == "__main__":
    print(score_profile(PROFILE))
    print(score_profile(PROFILE).total)
