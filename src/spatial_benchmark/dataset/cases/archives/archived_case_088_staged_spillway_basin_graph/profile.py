"""Reviewed source-only derivation for staged spillway basins."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    packet_sha256="f569fd98947badd5174ca4bcb8eb81ec061606243250a5c5d004374b68729265",
    sources=(
        "The inlet and left bank give S-to-J and S-to-K, with three independent outlets from J.",
        "The right bank gives K-to-C and K-to-B and the independent high B-to-D crest.",
        "The mounted plate gives the low stages from J to K and from D to J, and fixes inlet overflow at 7.5.",
    ),
    steps=(
        Step(
            "network",
            "J",
            ("v1", "v2", "v3"),
            "Recover the installed network of sills usable below overflow, keeping the low D-to-J check lip and high J-to-D passage distinct.",
        ),
        Step(
            "verdict",
            "Q",
            ("network",),
            "Check directed reachability from the inlet separately for each marked basin.",
        ),
    ),
    query_level=4,
    interfaces=("S-to-J inlet sill", "J-to-K interbank sill", "K-to-C basin sill"),
    judgment=FinalJudgment(
        kind="feasibility",
        shortcut="Discard the mounted sill directions.",
        witness="The eligible 1-unit check sill would give an extra inbound route from J to D, changing ABC to ABCD.",
    ),
    source_positions=(1, 3, 4),
)
