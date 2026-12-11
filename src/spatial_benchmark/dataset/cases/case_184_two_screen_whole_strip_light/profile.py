"""Source graph for the hidden lamp mount and disjoint lit support."""

from spatial_benchmark.dataset.authoring.difficulty import (
    AliasWitness,
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    packet_sha256="29eb8d1e03906adedc9b2be5bed7214c9ea2d27ba093c98f5b2694e6bc5257f1",
    sources=(
        "The complete receiver strip extents in one common horizontal register.",
        "Four edges of the two near slit apertures.",
        "Four independent edges of the far slit apertures.",
        "The separate side rail registers the actually occupied screen detents.",
        "An independent removable calibration peg makes a spot on the witness card and fixes the real lateral lamp.",
    ),
    steps=(
        Step(
            "lamp",
            "B2",
            ("v5",),
            "Back-project the real pin-shadow line to its point source on Y=0.",
            AliasWitness(
                "Use the other legitimate lamp rail mount.",
                "The lit support changes and C replaces A.",
                "The measured shadow location gives the real source coordinate.",
                nonlocal_resolution=True,
            ),
        ),
        Step(
            "register",
            "B2",
            ("v2", "v3", "v4"),
            "Place both active slit banks at the independently read depth.",
            AliasWitness(
                "Seat the near screen on its alternative 7-tick mount.",
                "The same lamp and strip geometry selects C in place of A.",
                "The painted foot in the side register occupies the nearer 4-tick seat.",
                nonlocal_resolution=True,
            ),
        ),
        Step(
            "support",
            "J",
            ("lamp", "register"),
            "Project each slit and intersect the disjoint unions.",
        ),
        Step(
            "whole",
            "Q",
            ("support", "v1"),
            "Require the entire strip to fit without bridging a dark gap.",
        ),
    ),
    query_level=4,
    source_positions=(1, 2, 3, 5, 6),
    interfaces=(
        "removable cast-shadow calibration",
        "independent near and far apertures",
        "common receiver",
    ),
    judgment=FinalJudgment(
        "feasibility",
        shortcut="Fill the min–max envelope, or require only that both endpoints are lit.",
        witness="The envelope gives ACD and the endpoints-only test gives AD. Whole-strip illumination gives A.",
    ),
)
