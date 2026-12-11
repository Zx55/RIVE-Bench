"""Reviewed evidence dependencies of the potting-table mat case."""

from spatial_benchmark.dataset.authoring.difficulty import DifficultyProfile, Step


PROFILE = DifficultyProfile(
    sources=(
        "The overhead view shows the complete bases of four trays with four color-matched leg heads.",
        "The left floor view shows the green mat center and rim beside the cream and charcoal table supports.",
        "The right floor view shows the plum mat center and rim beside the clay and ochre supports.",
    ),
    steps=(
        Step(
            "legs",
            "B1",
            ("v1", "v2", "v3"),
            "Bind each floor view to its signed pair of table legs and locate each colored tray in the common plan.",
        ),
        Step(
            "coverage",
            "I",
            ("legs",),
            "Complete both circular footprints from their visible centers and rims to locate their shared area under the table.",
        ),
        Step(
            "base",
            "Q",
            ("coverage", "v1"),
            "Find the tray whose entire rectangular base falls above both footprints.",
        ),
    ),
    source_positions=(1, 2, 4),
    query_level=2,
    packet_sha256="52e0d9c994c0dab189a684e01a825ede0c190b7ffcab2411119fcdab72db3e65",
    review_notes=(
        "Both smaller trays have centers in the overlap and one outer corner across a mat edge.",
        "The wide slate tray sits at table center. The extra stool has a centered circular top that could favor slate.",
        "The cropped floor views exclude the opposite mat, and the solid tabletop eclipses both circles in the overhead photo.",
    ),
)
