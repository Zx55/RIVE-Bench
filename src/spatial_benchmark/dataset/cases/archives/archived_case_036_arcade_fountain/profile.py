"""Structural profile of the registered exit and separate shortest walk test."""

from spatial_benchmark.dataset.authoring.difficulty import (
    AliasWitness,
    DifficultyProfile,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "The front view shows which of the two level decks carries the striped doorway.",
        "The reverse view shows the lower exit opening onto pale long pavers and the upper flight opening onto staggered blue-gray pavers.",
        "The plan shows both landing stones, the one-meter pavers, every route centerline and the circular fountain boundary.",
    ),
    steps=(
        Step(
            "stripe_level",
            "B1",
            ("v1",),
            "Assign the stripe to the low deck by its doorway and terrace level.",
        ),
        Step(
            "exit_landing",
            "B2",
            ("stripe_level", "v2", "v3"),
            "Retain the height between the doorways and register the correct outer landing by its pavers.",
            AliasWitness(
                "The reversed view can make the stripe-side mouth look aligned with the wrong outside landing.",
                "The other landing would use the blue branch rather than the teal branch.",
                "Treating each deck as level across the arcade and matching the pale and staggered pavers rejects the apparent alignment.",
            ),
        ),
        Step(
            "whole_length",
            "I",
            ("v3", "exit_landing"),
            "Sum every centerline segment from the selected landing, including the leg after each bench.",
        ),
        Step(
            "shortest_walk",
            "Q",
            ("whole_length",),
            "Choose the bench on the shortest complete route with the shared fountain cutback.",
        ),
    ),
    query_level=3,
    interfaces=("covered deck to plaza",),
    topology="Two loop-forming pairs of walks join the same fountain ring.",
    review_notes=(
        "The terracotta supplement gives a shorter first stretch and omits its long continuation.",
    ),
    source_positions=(1, 2, 4),
    packet_sha256="8723b1044c6ee727f51a6419abe548dc768e25e8a8bc64bd83cb09b14de1ebf9",
)
