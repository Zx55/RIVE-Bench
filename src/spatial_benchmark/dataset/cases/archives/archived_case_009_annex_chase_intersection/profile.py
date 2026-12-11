"""Profile the observed selection and finite-volume test."""

from spatial_benchmark.dataset.authoring.difficulty import (
    AliasWitness,
    DifficultyProfile,
    Step,
    score_profile,
)

PROFILE = DifficultyProfile(
    sources=(
        "Two west socket center positions on a known X/Y/Z grid and the inner diameter.",
        "Two east socket positions, with the opposite viewing direction on the same site grid.",
        "Both surveyed ends of the proposed A and B centerlines.",
        "Both proposed C positions, especially the X coordinate above the east loft.",
        "Both surveyed D positions in a separate vertical service bay.",
        "The flush red centering gauge at X 2.8 and its complete Y/Z chart.",
    ),
    steps=(
        Step(
            "west_grid",
            "B1",
            ("v1", "v6"),
            "Bind the two west socket centers to the signed vertical datum.",
        ),
        Step(
            "east_grid",
            "B1",
            ("v2", "v6"),
            "Bind the opposite-facing east centers into the same vertical datum.",
        ),
        Step(
            "socket_assignment",
            "B2",
            ("west_grid", "east_grid"),
            "Use the gauge sample to reject other pairings of the possible ends.",
            AliasWitness(
                "Join the higher West center to the lower East center instead.",
                "A and D enter instead of B.",
                "The real centering head lands by the south side of Y 1.5 in the pictured intermediate section.",
                True,
            ),
        ),
        Step(
            "bounded_bore",
            "J",
            ("socket_assignment", "v1", "v6"),
            "Place the true radial tube and perpendicular end faces in the common registered site frame.",
        ),
        Step(
            "trial_entry",
            "Q",
            ("bounded_bore", "v3", "v4", "v5"),
            "Determine whether any interior point of each line lies inside both end faces and inside the circular radial boundary.",
        ),
    ),
    query_level=4,
    source_positions=(1, 2, 3, 4, 5, 6),
    review_notes=(
        "The nonlocal socket assignment needs both photographed ends and the intermediate gauge location.",
        "C has a small distance to the extended axis but remains beyond the finite cap. A crosses in plan above or below the actual bore.",
        "The fixed trial pairs supply endpoints directly, so the reasoning claims no spatial navigation credit.",
    ),
    packet_sha256="7c20c70cd51a308d54663b4543ce592c8e4124fac6cb445b2843e22161ce15b2",
)

if __name__ == "__main__":
    print(score_profile(PROFILE))
    print(score_profile(PROFILE).total)
