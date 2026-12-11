"""Structural profile for the reviewed six-view pavilion item."""

from spatial_benchmark.dataset.authoring.difficulty import (
    AliasWitness,
    DifficultyProfile,
    Step,
)

PROFILE = DifficultyProfile(
    packet_sha256="360313ba994995fee6e3437223389bc31e33a8a833dc21cdd77aaba50eff2d43",
    sources=(
        "Unlocked single-collar carrier with two exposed colored targets and its gold index.",
        "Unlocked double-collar carrier with the complementary two colors and its gold index.",
        "Mounted carrier axes, distinct heights, gold end indexes and repeated silver collar groups.",
        "Frames A and B with their labeled three point support planes and fourth elevated targets.",
        "Frames C and D with their own marked support planes and elevated targets.",
        "The actual open and capped socket on the upper and lower mounted carrier axes.",
    ),
    steps=(
        Step(
            "upper_order",
            "B2",
            ("v1", "v3"),
            "Resolve the two hidden upper colors from the indexed direction of the single-collar carrier.",
            AliasWitness(
                "The opaque boots allow either color on either endpoint of the high carrier absent its open view.",
                "Swapping the two upper targets makes B and C align instead of A and D.",
                "The exposed green target is adjacent to the gold-ring index on the single-collar bar.",
            ),
        ),
        Step(
            "lower_order",
            "B2",
            ("v2", "v3"),
            "Resolve the two hidden lower colors and end-for-end direction in the mount.",
            AliasWitness(
                "The indexed bar seats in either direction on the symmetric clamp.",
                "Turning it end for end makes B and C align instead of A and D.",
                "The installed double-collar bar shows its gold rings on the nearer boot side, which is coral in the open photo.",
            ),
        ),
        Step(
            "pavilion_orientation",
            "J",
            ("upper_order", "lower_order"),
            "Determine the sign of the registered four-color volume from the two signed, crossed edges.",
        ),
        Step(
            "option_orientations",
            "I",
            ("v4", "v5"),
            "Read the four labeled oriented volumes from each supported base triangle and remaining apex.",
        ),
        Step(
            "proper_alignment",
            "I",
            ("pavilion_orientation", "option_orientations"),
            "Compare orientation signs under the common six distances to decide proper rigid alignment.",
        ),
        Step(
            "collar",
            "I",
            ("v4", "v5", "v6", "upper_order", "lower_order"),
            "Transport each brass collar midpoint with its matching endpoint colors and require the open socket.",
        ),
        Step(
            "fit",
            "Q",
            ("proper_alignment", "collar"),
            "Keep frames that align properly and deliver their collar to the same open socket.",
        ),
    ),
    query_level=2,
    source_positions=(1, 2, 3, 4, 5, 6),
)
