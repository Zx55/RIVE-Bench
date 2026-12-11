"""Private structural profile for the seven core RGBs."""

from spatial_benchmark.dataset.authoring.difficulty import (
    AliasWitness,
    DifficultyProfile,
    Step,
)

PROFILE = DifficultyProfile(
    packet_sha256="8758d86c99636fde0e1b7d42b5ba2fa6c394f994aecc43710b16cc585d17aba3",
    sources=(
        "Amber bank with visible striped thick edges and the common locating pins.",
        "Amber main spot and reference displacement on the keyed receiver.",
        "Teal bank independently oriented with the same locating pins.",
        "Teal main spot and reference displacement on the keyed receiver.",
        "Cradle A and B foot centers relative to their keyed seat.",
        "Cradle C and D foot centers relative to their keyed seat.",
        "Installed keyed detent offset, collar diameter and the four stock apertures on a common ruler.",
    ),
    steps=(
        Step(
            "amber_frame",
            "B1",
            ("v1", "v2"),
            "Transfer the four signed wedge axes into the amber receiver frame.",
        ),
        Step(
            "teal_frame",
            "B1",
            ("v3", "v4"),
            "Transfer the four signed wedge axes into the rotated teal receiver frame.",
        ),
        Step(
            "amber_ports",
            "B2",
            ("amber_frame",),
            "The central amber spot admits the red-key corner or the next corner across its row.",
            AliasWitness(
                "The opposite end of the amber row also bends onto its center.",
                "Changing the recovered source changes which cradles support it.",
                "The teal wedge at the rival port bends away from its central spot.",
                nonlocal_resolution=True,
            ),
        ),
        Step(
            "teal_ports",
            "I",
            ("teal_frame",),
            "The central teal spot admits the two corners on the side of the red key.",
        ),
        Step(
            "active_port",
            "J",
            ("amber_ports", "teal_ports"),
            "The common source is the corner beside the red pin.",
        ),
        Step(
            "cradle_frame",
            "B0",
            ("active_port", "v5", "v6"),
            "Locate the corresponding center in each keyed cradle.",
        ),
        Step(
            "support",
            "I",
            ("cradle_frame",),
            "Check the center against the three open half-planes of each foot triangle.",
        ),
        Step(
            "clearance",
            "I",
            ("v7",),
            "Apply the signed fitted offset and compare the complete circular collar with the opening.",
        ),
        Step(
            "verdict",
            "Q",
            ("support", "clearance"),
            "Require both point support inside the triangle and finite collar clearance.",
        ),
    ),
    query_level=2,
    review_notes=(
        "Two independently oriented wedge banks create overlapping source sets. The context crop repeats only the reference side.",
    ),
    source_positions=(1, 2, 3, 4, 5, 6, 7),
)
