from spatial_benchmark.dataset.authoring.difficulty import (
    AliasWitness,
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "Active guide tongue is unambiguously seated across one outlet when exposed. Clip tabs identify route sides.",
        "Joined route clips and two different whole grade profiles relative to the level masonry.",
        "Two equal-height hub centers, forward keyed datum and deck edge.",
        "Each uniform block outline and its placement registered to the same deck studs.",
    ),
    steps=(
        Step(
            "route",
            "B2",
            ("v1", "v2"),
            "Distinguish active switch and bind the correct signed grade profile.",
            AliasWitness(
                "Both routes share the same entrance and level gallery stop. The actual fitted guide tongue routes to one profile. Each grade run is longer than two horizontal wheelbase spans, so the cart really attains the steepest positive and negative grades.",
                "Using only the flat endpoints accepts ABCD for both routes. Testing positive grades alone incorrectly accepts C with the public setting. Selecting the alternate real profile admits B and changes AD to ABD.",
                "Distinguish active switch and bind the correct signed grade profile.",
                True,
            ),
        ),
        Step(
            "support",
            "B1",
            ("v3", "v4"),
            "Bind actual wheelbase and uniform centers via keyed deck studs.",
        ),
        Step(
            "stability",
            "Q",
            ("route", "support"),
            "Test tipping at both interior pitch extrema for every candidate.",
        ),
    ),
    query_level=2,
    source_positions=(1, 3, 4, 5),
    judgment=FinalJudgment(
        "swept_envelope",
        "Using only the flat endpoints accepts ABCD for both routes. Testing positive grades alone incorrectly accepts C with the public setting. Selecting the alternate real profile admits B and changes AD to ABD.",
        "default key AD, alternate ABD",
    ),
    packet_sha256="75877af3d5e1a1f899461115041575555e2eeb317e3afa9798cbc945aa980539",
)
