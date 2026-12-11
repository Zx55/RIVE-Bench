"""Evidence profile for the frozen gravity test stand originals."""

from spatial_benchmark.dataset.authoring.difficulty import DifficultyProfile, Step

PROFILE = DifficultyProfile(
    sources=(
        "Red sleeve, capped second mount, and yellow handle on the open feeder.",
        "Docked handle and the teal and ochre ends of the stand rails.",
        "Guide wall and divider relative to both vertical inspection datums.",
        "Four chute outlets and their corresponding labeled cup rims.",
    ),
    steps=(
        Step(
            "drop_lane",
            "B1",
            ("v1", "v2"),
            "Transfer the sleeve's local handle-side offset to the docked feeder.",
        ),
        Step(
            "downhill_end",
            "I",
            ("v2", "v3"),
            "Compare the unbroken guides against the uprights to recover the slope sign.",
        ),
        Step(
            "cup_registration",
            "B0",
            ("v3", "v4"),
            "Associate the separate fixed chute outlets with their cup labels.",
        ),
        Step(
            "catch",
            "Q",
            ("drop_lane", "downhill_end", "cup_registration"),
            "Follow the ball along the recovered lane to its downhill cup.",
        ),
    ),
    query_level=1,
    packet_sha256="ebb92b216cc6ca98fef3b10f3e312f1ef6d640f7d512b043c1866ed767cef7fd",
)
