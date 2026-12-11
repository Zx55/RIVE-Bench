"""Evidence profile for the frozen print registration jig originals."""

from spatial_benchmark.dataset.authoring.difficulty import DifficultyProfile, Step

PROFILE = DifficultyProfile(
    sources=(
        "Crank's current stop, shaft center, and open slot to the other stop.",
        "Four spur gears, three external contacts, and equal-size gears on the end shafts.",
        "Starting arm, stamp face center and radius, brass bolt, and steel screw.",
        "Reversed fixed-frame chart with both screws and four pad footprints.",
    ),
    steps=(
        Step(
            "crank_sense",
            "I",
            ("v1",),
            "Read which way the crank must turn through its fixed quarter-turn.",
        ),
        Step(
            "output_turn",
            "I",
            ("crank_sense", "v2"),
            "Propagate rotation through the three gear contacts and the one-to-one overall ratio.",
        ),
        Step(
            "plate_frame",
            "B1",
            ("v3", "v4"),
            "Register the two fasteners to recover the nearly half-turned plate frame.",
        ),
        Step(
            "final_stamp",
            "I",
            ("output_turn", "plate_frame", "v3"),
            "Transfer the rotated stamp center and its footprint into the plate chart.",
        ),
        Step(
            "support",
            "Q",
            ("final_stamp", "v4"),
            "Check that a pad contains the whole round stamp face.",
        ),
    ),
    query_level=1,
    packet_sha256="680a17d8c493e9933680d1db000ee6c78441f0aff152d0007460cf0562b765ed",
)
