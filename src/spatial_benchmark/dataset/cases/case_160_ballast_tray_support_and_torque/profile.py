"""Reviewed minimal geometric argument."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    packet_sha256="87cc86e58d431c620c9a2a39d5253f5563c34a04d1ba68f2d7757c8a5c641988",
    sources=(
        "The unloaded tray is centered. The masses and coordinates of the two possible underside seats are marked.",
        "The mounting lug registers the four proposed local slide positions onto the installed tray axis.",
        "The support pad outline is a finite rectangle stated in the installed datum.",
        "Only the movable workpiece contributes to the tested hinge load. The stamped limit is the first prohibited moment.",
        "A separate underside view shows the fitted cartridge and retaining bar at one of the two stamped seats.",
    ),
    steps=(
        Step(
            "local",
            "I",
            ("v1", "v2"),
            "Read the three masses and both registered ballast positions.",
        ),
        Step(
            "frame",
            "B1",
            ("v2", "v3"),
            "Use the slide and tray pad photograph to bind the installed reference directions.",
        ),
        Step(
            "installed_ballast",
            "B1",
            ("v1", "v5"),
            "Match the occupied round or square seat to its surveyed coordinate.",
        ),
        Step(
            "recover",
            "I",
            ("local", "frame", "installed_ballast"),
            "Recover the combined mass moment in both directions for each local placement.",
        ),
        Step(
            "compete",
            "J",
            ("recover", "v4"),
            "Check the independent carried load torque against the hinge limit.",
        ),
        Step(
            "verdict",
            "Q",
            ("compete",),
            "Keep candidates satisfying both footprint axes and carried load limit.",
        ),
    ),
    query_level=2,
    interfaces=("ballast tray", "reversed slide", "bearing pads", "tested hinge"),
    judgment=FinalJudgment(kind="feasibility"),
    source_positions=(2, 3, 4, 5, 6),
)
