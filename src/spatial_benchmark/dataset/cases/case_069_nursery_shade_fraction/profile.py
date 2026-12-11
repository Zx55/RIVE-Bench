"""Private evidence chain for nursery shadow coverage."""

from spatial_benchmark.dataset.authoring.difficulty import (
    AliasWitness,
    DifficultyProfile,
    Step,
    score_profile,
)

PROFILE = DifficultyProfile(
    sources=(
        "Calibrated upright post, round terminal shadow and signed ground coordinates.",
        "Full upper board, its height, and plumb surveyed corners on the common grid.",
        "Lower board at the check position, its height, and the two marked slide positions.",
        "Silver tongue seated in one of the two available rail stops.",
        "Four lettered bed rectangles surveyed before board installation.",
    ),
    steps=(
        Step(
            "direction",
            "I",
            ("v1",),
            "Recover the signed two-axis run per unit height from the post foot and terminal shadow.",
        ),
        Step(
            "upper",
            "B1",
            ("v2", "v5"),
            "Register the upper board outline and the propagation beds in the common signed site chart.",
        ),
        Step(
            "lower_check",
            "B1",
            ("v3", "v5"),
            "Register the check-position lower board and slide travel in the bed survey grid.",
        ),
        Step(
            "fitting",
            "B2",
            ("lower_check", "v4"),
            "Relate the occupied mouth in the tight fitting to the possible board placements in the check photo.",
            AliasWitness(
                "The tongue could occupy the other physical retaining stop.",
                "Beds A, B and D cross the threshold instead of A and C.",
                "The silver exposed tongue is in Stop 1, distinguished from the open Stop 2 in the fitting photo.",
                True,
            ),
        ),
        Step(
            "projection",
            "J",
            ("direction", "upper", "fitting"),
            "Apply the same measured sun direction at both board elevations to project their different footprints onto the bed plane.",
        ),
        Step(
            "coverage",
            "Q",
            ("projection", "v5"),
            "Clip both projected rectangles to each bed and compare the area of their union with half of that bed.",
        ),
    ),
    query_level=4,
    source_positions=(1, 2, 3, 4, 5),
    packet_sha256="65571da032af0c0c03f2958a59dcd5e1e3a270506ae01ca63576696655149824",
    review_notes=(
        "C crosses half only when both shade contributions are combined.",
        "B would cross half if the common region were counted twice.",
        "The two measurements are taken before fitting and the only given test sunlight is the post cast.",
        "The five evidence roles use a common surveyed frame and confer no navigation credit.",
    ),
)

if __name__ == "__main__":
    print(score_profile(PROFILE))
    print(score_profile(PROFILE).total)
