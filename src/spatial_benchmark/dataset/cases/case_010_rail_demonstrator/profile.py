"""Evidence profile for the frozen rail demonstrator originals."""

from spatial_benchmark.dataset.authoring.difficulty import (
    AliasWitness,
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "Orange-banded target, both initial stops, colored studs, and handed corner datum.",
        "Exposed guide module, indexed stops, and rails connecting opposite ports.",
        "Both anonymous carriers at the near-hood stops after the first pulse.",
        "Both anonymous carrier positions after the second pulse.",
        "Final anonymous carrier positions with the same fixed frame landmarks.",
        "Keyed home orientation, fitted single turning flank, solid stalk and telescopic limit against the fine jig.",
        "Pad centers and fixed post in the registered deck survey.",
    ),
    steps=(
        Step(
            "start_row",
            "B1",
            ("v1", "v2"),
            "Use the signed stud frame to place the initially marked carrier on the installed rail chart.",
        ),
        Step(
            "near_stop",
            "I",
            ("start_row", "v3"),
            "Use the one-stop brake rule and first occupancy to track the carrier to the hood.",
        ),
        Step(
            "crossing_identity",
            "B2",
            ("near_stop", "v2", "v4"),
            "Use the exposed through guides to resolve which anonymous second-pulse carrier is the target.",
            alias=AliasWitness(
                alternative="Two concealed U-return guides swap the tracked carrier's row with the same anonymous occupancies.",
                effect="The matched alternate terminal pivot reaches A instead of D.",
                decisive_cue="The cover-off survey visibly connects each inlet to its opposite same-row outlet.",
            ),
        ),
        Step(
            "terminal_stop",
            "I",
            ("crossing_identity", "v2", "v5"),
            "Follow the next legal neighbor to the final occupied stop.",
        ),
        Step(
            "pad_pivot",
            "B1",
            ("terminal_stop", "v5", "v7"),
            "Transfer the recovered stop to the pad layer using the colored studs and handed datum.",
        ),
        Step(
            "arm_radius",
            "B0",
            ("v6", "v7"),
            "Express the jig's pivot-to-tip length in the surveyed pad grid's units.",
        ),
        Step(
            "arm_branch",
            "B2",
            ("v6", "v7"),
            "Recover the sense of the only permitted swing from the physically fitted stop.",
            AliasWitness(
                "The other installed stop fits the same keyed home and arm dimensions.",
                "Its angular sweep would admit B instead of D.",
                "The fitted stop is on the positive Y side of the stowed arm.",
            ),
        ),
        Step(
            "reach",
            "Q",
            ("pad_pivot", "arm_radius", "arm_branch", "v7"),
            "Check both radial reach and the complete angular sweep of the solid stalk.",
        ),
    ),
    query_level=4,
    judgment=FinalJudgment(
        kind="swept_envelope",
        shortcut="Treat reach at the target bearing as equivalent to a feasible swing.",
        witness="B and D are within its maximum extension. Only B sweeps through the fixed post.",
        query_steps=(),
    ),
    review_notes=(
        "The rail connectivity is part of identity recovery within one apparatus.",
    ),
    packet_sha256="6a16e16559663fd13bb0729b6580d17ab07dd496303cf80fa5564046f46c574b",
)
