"""Private source graph and observation roles."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "The opposed fitted rollers fix the two signed velocities from the common time unit.",
        "The starts of the left and right trays in each setup set the affine meeting time and location.",
        "The actual jaws delimit the admissible spatial opening, and the linked stop gives the final open instant.",
    ),
    steps=(
        Step(
            "drive",
            "I",
            ("v1",),
            "Recover the two signed tray speeds from the keyed feed sample.",
        ),
        Step(
            "meeting",
            "I",
            ("drive", "v2"),
            "Solve their meeting time and location from each pair of same-datum starts.",
        ),
        Step(
            "verdict",
            "Q",
            ("meeting", "v3"),
            "Intersect the event position and time with the independent aperture and cutoff.",
        ),
    ),
    query_level=2,
    interfaces=(
        "Coupled opposing tray feeds",
        "Two loaded tray guides",
        "Clamp opening and cutoff",
    ),
    packet_sha256="f3e3ac9bf7b345d7a5738dc1b0adc8b4c2d03d1cad66a5e359b7761753f7a4ed",
    source_positions=(1, 2, 3),
    judgment=FinalJudgment(
        kind="interior_events",
        shortcut="no time gate",
        witness="no time gate yields BCD; full evaluation yields BC.",
        query_steps=(),
    ),
)
