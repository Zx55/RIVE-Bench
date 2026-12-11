"""Shortest supported argument for continuous full-rectangle visibility."""

from spatial_benchmark.dataset.authoring.difficulty import (
    AliasWitness,
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    packet_sha256="5be7343a82bca2a68950ae480e1fcb33b31c2a5b55694ee73b56a48c84bf2a69",
    sources=(
        "A side rail shows all three depths in a common longitudinal scale.",
        "The rear slide audit shows the four start and end marks at their unraised heights.",
        "The actual suspended mask and fixed outer post have separate rectangular silhouettes.",
        "A front view shows all four edges of the rectangular target sign.",
        "The separate camera adapter view resolves the fitted riser.",
    ),
    steps=(
        Step(
            "riser",
            "B2",
            ("v2", "v5"),
            "Recover the actual height of all four camera trajectories.",
            AliasWitness(
                "Install the flush instead of the raised riser.",
                "C loses vertical clearance and the answer becomes B.",
                "The adapter latch sits at the raised stop.",
                nonlocal_resolution=True,
            ),
        ),
        Step(
            "mask",
            "B2",
            ("v1", "v3"),
            "Register the fitted mask and fixed post to their common depth.",
            AliasWitness(
                "Use the other carriage detent and leave the riser unchanged.",
                "The left-mounted mask covers B's sweep and the answer becomes C.",
                "The mounted mask occupies only the engaged carrier position.",
                nonlocal_resolution=True,
            ),
        ),
        Step(
            "sweep",
            "J",
            ("riser", "mask", "v4"),
            "Project the entire sign rectangle through every point of the linear slide.",
        ),
        Step(
            "full",
            "Q",
            ("sweep",),
            "Require each swept rectangular footprint to stay disjoint from both opaque masks.",
        ),
    ),
    query_level=4,
    interfaces=(
        "mounted camera adapter",
        "finite sign-to-mask sightline corridor",
        "continuous slide limits",
    ),
    source_positions=(1, 2, 3, 5, 6),
    judgment=FinalJudgment(
        "feasibility",
        shortcut="Trace only the start and stop, or only the sign center.",
        witness="Both shortcuts admit A, which loses the lower part of the sign to the mask in mid-stroke.",
    ),
)
