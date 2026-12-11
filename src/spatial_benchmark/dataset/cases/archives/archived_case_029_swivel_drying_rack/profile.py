"""Temporal correspondence supplies the rack for one parked comparison."""

from spatial_benchmark.dataset.authoring.difficulty import (
    AliasWitness,
    DifficultyProfile,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "The position of the fixed coral peg in the first registered top photograph.",
        "The same coral peg after the two racks swing in opposite directions.",
        "The differently colored parking catches on the wall and the row of four hooks.",
    ),
    source_positions=(1, 2, 3),
    packet_sha256="51aa2f3754f47d7efbb16094f2f9dd18f9bbca56723ee83fc7c62174ac553051",
    steps=(
        Step(
            "attachment",
            "B2",
            ("v1", "v2"),
            "Identify the rack whose test swing carries the observed peg between its two projected positions.",
            AliasWitness(
                "The opposite rack can place a peg at either photographed location when viewed in isolation.",
                "That rack carries the peg to the other half of the wall.",
                "The fixed wall mount aligns the two photographs. The peg shifts right, with the upper rack.",
            ),
        ),
        Step(
            "closest_hook",
            "Q",
            ("attachment", "v1", "v3"),
            "Park that rack in its matching catch and compare the peg with the four equal-height hooks.",
        ),
    ),
    query_level=2,
    review_notes=(
        "The extra view shows a loose spring clip with a similar coral color beside the drying rack.",
        "Either top frame permits the opposite owner. Moving the catches alone keeps both top frames but changes the answer.",
    ),
)
