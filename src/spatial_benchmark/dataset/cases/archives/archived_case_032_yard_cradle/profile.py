"""Structural profile for registering a cradle and testing how it seats."""

from spatial_benchmark.dataset.authoring.difficulty import (
    AliasWitness,
    DifficultyProfile,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "The tipped cradle shows its underside shoe, projecting peg, centered cross and clipped corner.",
        "The lowered cradle shows its top cross and the same corner beside two different curb caps.",
        "The bay plan shows the matching curb caps, the four crosses and each raised rest and receiver.",
    ),
    steps=(
        Step(
            "cradle_frame",
            "B2",
            ("v1", "v2"),
            "Register the visible underside to the lowered chassis using the clipped corner and cross.",
            AliasWitness(
                "An end-for-end placement fits what the tipped underside alone shows.",
                "The transported shoe and pin would align with the violet bay.",
                "The lowered view puts the clipped corner on the opposite image side from the underside view.",
            ),
        ),
        Step(
            "yard_frame",
            "B1",
            ("v2", "v3", "cradle_frame"),
            "Use the two banded curb caps to express the lowered shoe and pin offsets in the docking plan.",
        ),
        Step(
            "rests_and_sockets",
            "I",
            ("v3",),
            "Recover the full extents of each rest and the offset of its receiver from the centering cross.",
        ),
        Step(
            "final_alignment",
            "Q",
            ("yard_frame", "rests_and_sockets"),
            "Check full shoe containment and simultaneous pin alignment in each bay.",
        ),
    ),
    query_level=3,
    review_notes=(
        "The green and blue rests have the same center and socket offset. The green edges leave part of the shoe unsupported.",
    ),
    source_positions=(1, 2, 4),
    packet_sha256="f002b151d9b2929874805c63b61384184e0f9b3cd8f75d39b7cc4f83b12306b2",
)
