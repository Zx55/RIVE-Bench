"""Private dependency graph for the five ravine observations."""

from spatial_benchmark.dataset.authoring.difficulty import (
    AliasWitness,
    DifficultyProfile,
    Step,
    score_profile,
)

PROFILE = DifficultyProfile(
    sources=(
        "The two dark laminations and the signed along-X height chart on the Y-zero rock exposure.",
        "The same lamination pair and the signed along-Y chart on the X-zero exposure.",
        "The real fork reaching one unique dark band on the upright split rock.",
        "Both endpoints of A and B, their covered cut coordinate and shared course base.",
        "Both endpoints of C and D, their covered cut coordinate and shared course base.",
    ),
    steps=(
        Step(
            "x_face",
            "B1",
            ("v1", "v4"),
            "Register the marked Y-zero section's horizontal axis and elevations to the common quarry frame.",
        ),
        Step(
            "y_face",
            "B1",
            ("v2", "v5"),
            "Register the X-zero section and its signed along-Y and height coordinates to the same frame.",
        ),
        Step(
            "x_slopes",
            "I",
            ("x_face",),
            "Read the X slope and intercept for each plausible dark lamination.",
        ),
        Step(
            "y_slopes",
            "I",
            ("y_face",),
            "Read the Y slope and intercept for each plausible dark lamination.",
        ),
        Step(
            "fork_match",
            "B2",
            ("v1", "v2", "v3"),
            "Link the fork to the same lamination order across both tilted cut traces.",
            AliasWitness(
                "Follow the equally dark band with sage below and rust above.",
                "The other fitted plane yields C and D.",
                "The fork enters the dark core with rust below and sage above.",
                True,
            ),
        ),
        Step(
            "selected_plane",
            "J",
            ("x_slopes", "y_slopes", "fork_match"),
            "Fuse both registered slopes and one intercept for the layer selected by its observed lamination.",
        ),
        Step(
            "segment_crossings",
            "Q",
            ("selected_plane", "v4", "v5"),
            "Test whether each remote segment's marker centers lie on strictly opposite sides of the extrapolated plane.",
        ),
    ),
    query_level=2,
    source_positions=(1, 2, 3, 4, 5),
    review_notes=(
        "Both early trace reconstructions fit common local coordinates and retain physically plausible strata.",
        "The quarry frame uses signed station plates and equal-height masonry starting at the same path.",
        "An untilted plane gives AB, the X slope alone gives C, and the Y slope alone gives A.",
    ),
    packet_sha256="4e223cb4ec7d5c74ad95b5f15222eb87fde86922e8bac99b55d142beb53f69ee",
)

if __name__ == "__main__":
    print(score_profile(PROFILE))
    print(score_profile(PROFILE).total)
