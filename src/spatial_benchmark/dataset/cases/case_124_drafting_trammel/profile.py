"""Track the keyed shape and the answer-changing interior crossings."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    packet_sha256="529b37325987f5d018d97dfabe6cfbe339fbd2c82b5ee94ea270f8adffcf430e",
    sources=(
        "The perpendicular retained rails show which rail takes each uniquely shaped shoe.",
        "The tool bar exposes the shoe separation and the stylus offset from the square end.",
        "The registered witness paper shows four finite line segments and their boundaries.",
    ),
    steps=(
        Step(
            "shoe",
            "B1",
            ("v1", "v2"),
            "Bind the fixed tracing offset to the rail directions using their keys.",
        ),
        Step(
            "stylus",
            "I",
            ("shoe",),
            "Recover the anisotropic traced locus from rigid shoe separation.",
        ),
        Step(
            "answer",
            "Q",
            ("stylus", "v3"),
            "Find the interior crossing of the stylus locus with each finite line.",
        ),
    ),
    query_level=4,
    judgment=FinalJudgment(
        kind="interior_events",
        shortcut="Treat the stylus as centered on the bar or inspect only the end poses.",
        witness="The eccentric stylus crosses the finite B and C segments at interior configurations. A centered stylus crosses none.",
    ),
    interfaces=("cross rail to bar", "up rail to bar", "paper to guide corner"),
    source_positions=(1, 2, 3),
)
