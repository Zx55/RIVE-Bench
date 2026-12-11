"""Private dependencies for stock calibration and intrinsic development."""

from spatial_benchmark.dataset.authoring.difficulty import (
    AliasWitness,
    DifficultyProfile,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "Lettered front fans with four indexed cutting marks, a gold start and a blue middle seam.",
        "Rear fan stocks with four cutting marks, gold start, pink middle seam, and separate physical carriage keys.",
        "Gold start socket and keyed rear carrier for the first two hubs.",
        "Gold start socket and keyed rear carrier for the other two hubs.",
        "Three keyed cutting tools and a separate pinned template showing two crease rays relative to gold.",
    ),
    steps=(
        Step(
            "mate",
            "B2",
            ("v1", "v2", "v3", "v4"),
            "Match rear stock halves to physically engaged front halves using the independent key systems.",
            AliasWitness(
                "The identical side sockets permit rear stocks to exchange places.",
                "A rear exchange changes BC to AC or B.",
                "The mounted tab resolves which rear carriage shares each hub.",
            ),
        ),
        Step(
            "calibrate",
            "I",
            ("v5",),
            "Read the matched cutter angles as exact counts of holes on the full-turn detent plates.",
        ),
        Step(
            "pins",
            "I",
            ("v5",),
            "Read the blue and pink template rays independently from the common gold pin along the clockwise detents.",
        ),
        Step(
            "angles",
            "J",
            ("mate", "calibrate"),
            "Collect the intrinsic face angles on the assembled halves in the signed circuit from the gold seam.",
        ),
        Step(
            "develop",
            "I",
            ("angles",),
            "Develop the sectors and recover both middle seam angles and total turn for each candidate.",
        ),
        Step(
            "registration",
            "J",
            ("develop", "pins"),
            "Compare both crease rays with the independent template and check that the sectors close the disk.",
        ),
        Step(
            "cover",
            "Q",
            ("registration",),
            "Decide which hubs can accept the pinned flat sheet with every seam registered.",
        ),
    ),
    interfaces=(
        "stock fans to two assembled mount sites",
        "stamped shapes to indexed angle cutters",
        "developed stock seams to the independent pinned template",
    ),
    source_positions=(1, 2, 3, 4, 5),
    packet_sha256="39df8bc56bdf11a1c4dbd040cd0c8dfe954f82e7365bb992768cbf0c73b67282",
    query_level=3,
    review_notes=(
        "A full turn alone accepts all four hubs.",
        "The blue ray alone accepts A as well as B and C. The pink ray alone accepts D as well as B and C.",
    ),
)
