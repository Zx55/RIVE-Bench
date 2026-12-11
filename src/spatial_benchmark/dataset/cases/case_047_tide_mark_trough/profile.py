"""Private proposed solution dependencies for the five source frames."""

from spatial_benchmark.dataset.authoring.difficulty import DifficultyProfile, Step

PROFILE = DifficultyProfile(
    sources=(
        "Detached front liner with a sloped tide mark and a teal/red pair of locating bolts.",
        "Turned detached side liner with a second slope and red/graphite locating bolts.",
        "Plan of the empty keyed vat with the installed eye centers and a plan scale.",
        "Turned removable floor tray with four lettered patches and the keyed sockets.",
        "Matching eye units on a level support with their separate heights and a vertical scale.",
    ),
    steps=(
        Step(
            "front_slope",
            "B1",
            ("v1", "v3"),
            "Register the front liner by its single teal and double red keys, then read its signed tide rise per span.",
        ),
        Step(
            "side_slope",
            "B1",
            ("v2", "v3"),
            "Register both ends and the upright direction of the turned side liner, then recover its signed tide rise per span.",
        ),
        Step(
            "old_vertical",
            "I",
            ("front_slope", "side_slope"),
            "Use the two slopes to recover the downward normal in vat coordinates.",
        ),
        Step(
            "eye_heights",
            "I",
            ("v3", "v5"),
            "Match all four labeled hanger units and bring the eye heights into the plan scale.",
        ),
        Step(
            "floor_hits",
            "I",
            ("old_vertical", "eye_heights"),
            "Project each eye along the recovered downward normal to the vat floor using its own height.",
        ),
        Step(
            "tray_chart",
            "B1",
            ("floor_hits", "v4"),
            "Register the rotated floor tray using the keyed sockets and transport the drop points.",
        ),
        Step(
            "containment",
            "Q",
            ("tray_chart",),
            "Compare two signed bounds on each axis for strict matching patch containment.",
        ),
    ),
    source_positions=(1, 2, 3, 4, 5),
    query_level=2,
    packet_sha256="0395e3c5a30acab3deee8b1dd1110b0af4a9a7cec5367bd048e4d416f798e552",
)
