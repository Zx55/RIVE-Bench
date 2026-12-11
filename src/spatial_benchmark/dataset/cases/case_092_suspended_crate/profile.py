"""Sling identity, apex triangulation and the independent world-height judgement."""

from spatial_benchmark.dataset.authoring.difficulty import (
    AliasWitness,
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    packet_sha256="43b8176efb97fc978a08e511cea9d0a6f4c48c8795299cf9640db0b960277ee3",
    sources=(
        "A survey of both taut full slings shows end types and hook-to-eye lengths.",
        "The upright crate photograph gives the matching eye centers and four peg tips.",
        "The open balancing window shows both calibrated balance candidates and repeated mounting eyes.",
        "The fixed guide shows the gold hook height and the grey rail's upper edge in one metric frame.",
        "The trim hatch shows which equal-mass cartridge is locked and which is spare.",
    ),
    steps=(
        Step(
            "sling_lengths",
            "B2",
            ("v1", "v2"),
            "Assign each measured rope length to the actual eye center.",
            AliasWitness(
                "Swap slings because of the similar steel snap links.",
                "The swapped slings lower B under the grey rail.",
                "The short sling ends in the round brass eye and the long one in a square teal clevis.",
            ),
        ),
        Step(
            "apex",
            "I",
            ("sling_lengths",),
            "Recover the local hook apex as the intersection of two distinct distance constraints.",
        ),
        Step(
            "fitted_datum",
            "B2",
            ("v3", "v5"),
            "Read the balance position from the register for the uniquely locked trim cartridge.",
            alias=AliasWitness(
                "Use the spare trim cartridge's balance mark.",
                "Both assemblies tilt left, but the spare mark gives BD instead of D.",
                "The fitted cartridge is retained by the marked lock bar and matches its calibrated mark.",
                nonlocal_resolution=True,
            ),
        ),
        Step(
            "plumb",
            "J",
            ("apex", "fitted_datum"),
            "Use the registered balance mark and apex to fix the local plumb vector without needing the suspended photo.",
        ),
        Step(
            "wall_test",
            "Q",
            ("v2", "plumb", "v4"),
            "Compare the four full transformed peg-tip heights to the common rail level.",
        ),
    ),
    query_level=3,
    interfaces=("fitted trim register", "crate-local to guide wall elevation"),
    source_positions=(1, 2, 3, 5, 6),
    judgment=FinalJudgment(
        "feasibility",
        shortcut="Infer clearance solely from the direction of tilt.",
        witness="The same apex and tilt direction admit D at datum I and BD at datum II.",
    ),
)
