"""Recover the removable screen and trace a finite sight bundle."""

from spatial_benchmark.dataset.authoring.difficulty import (
    AliasWitness,
    DifficultyProfile,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "The red panel interrupts the blue edge at the left pale rail stop.",
        "The blue panel interrupts the green edge at the right pale rail stop.",
        "The prepared plate openings with two corresponding brass pin heads on each.",
        "The empty bed with fixed rail spacing, the finite viewing ring and four colored dots.",
    ),
    source_positions=(1, 2, 3, 4),
    packet_sha256="b25b7bcaa41eb2f88cd3b82b0129798587e68d2e36fc74495e82cac47fe0b513",
    steps=(
        Step(
            "near_pair",
            "B2",
            ("v1",),
            "Match the left cutoffs to the queried pale-trim rack and order the red and blue screens.",
            AliasWitness(
                "The neighboring dark-trim rack orders blue before red.",
                "Removing blue instead sends visibility to the red dot.",
                "The pale stop sleeve in the first crop belongs to the bed with the brass eye.",
            ),
        ),
        Step(
            "far_pair",
            "B1",
            ("v2", "v4"),
            "Use the other rail stop to order blue before green.",
        ),
        Step(
            "remove",
            "I",
            ("near_pair", "far_pair"),
            "Remove the actual red front plane.",
        ),
        Step(
            "register",
            "B1",
            ("v3", "v4"),
            "Transfer each screen's apertures into the bearing frame using the brass pins.",
        ),
        Step(
            "sight",
            "Q",
            ("remove", "register", "v4"),
            "Trace each dot's finite bundle through both faces of the two surviving screens.",
        ),
    ),
    query_level=3,
    interfaces=(
        "installed left edge to rail bed",
        "installed right edge to rail bed",
        "staging bench to rail bed",
    ),
    review_notes=(
        "The two apparently open straight-on dots separate once the actual finite guide point sets the two incidence coordinates.",
        "The spare rack seen at the end would imply a different removal and verdict.",
    ),
)
