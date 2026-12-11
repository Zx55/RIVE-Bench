"""Evidence profile for the frozen watering-wand originals."""

from spatial_benchmark.dataset.authoring.difficulty import DifficultyProfile, Step

PROFILE = DifficultyProfile(
    sources=(
        "Bead center relative to the first hood's physical cross and offset ticks.",
        "Bead center relative to the second hood's cross and offset ticks.",
        "First hood foot, aim stud, mirror stripe, and numbered metre tiles.",
        "Second hood foot, aim stud, mirror stripe, and the common grid.",
        "Eye centers and row plaques, height grid, and tether-length gauge.",
    ),
    steps=(
        Step(
            "first_bearing",
            "B1",
            ("v1", "v3"),
            "Map the first reticle's signed offsets into the world frame from the surveyed aim direction.",
        ),
        Step(
            "second_bearing",
            "B1",
            ("v2", "v4"),
            "Map the second reticle's signed offsets into that frame from its own surveyed aim direction.",
        ),
        Step(
            "first_return",
            "I",
            ("first_bearing", "v3"),
            "Reflect the first bearing at its surveyed vertical face.",
        ),
        Step(
            "second_return",
            "I",
            ("second_bearing", "v4"),
            "Reflect the second bearing at its surveyed vertical face.",
        ),
        Step(
            "pickup_point",
            "J",
            ("first_return", "second_return"),
            "Combine the independent optical rays to recover the bead's position and height.",
        ),
        Step(
            "tether_reach",
            "Q",
            ("pickup_point", "v5"),
            "Compare each eye's full spatial distance from the recovered point with the tether limit.",
        ),
    ),
    query_level=1,
    review_notes=(
        "The nearest eye in plan can still fail the three-dimensional range test.",
    ),
    packet_sha256="b0339980d644e2a5f6926f10d957b39dbe6bef8d86031e715a8feb133d8cd13c",
)
