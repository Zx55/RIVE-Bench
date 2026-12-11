"""Pre-evaluation structural difficulty and original evidence positions."""

from spatial_benchmark.dataset.authoring.difficulty import DifficultyProfile, Step

PROFILE = DifficultyProfile(
    packet_sha256="68698e0bf6b192102553dd6316d2fb838b5f8cb1f955005bdf944fe706296472",
    sources=(
        "The wet-side compartment plan binds the inlet and each capped outlet to its sump.",
        "An indexed close view exposes the six connecting sill crests in named passageways.",
        "The four capped outlet centers lie at visible heights on one common datum.",
        "The uncapped red overflow fixes the maximum source level reached during filling.",
    ),
    steps=(
        Step(
            "network",
            "B0",
            ("v1", "v2"),
            "Associate each observed sill crest and inspection port with its true compartment.",
        ),
        Step(
            "minimum",
            "I",
            ("network",),
            "Find each compartment's minimum connecting waterline across alternative paths.",
        ),
        Step(
            "wet",
            "Q",
            ("minimum", "v3", "v4"),
            "Combine the passage threshold and capped outlet height, then compare with the overflow crest.",
        ),
    ),
    query_level=4,
    interfaces=("container compartments", "shared outlet datum"),
    review_notes=(
        "The low sill from U into W does not provide a source path without first overtopping the higher S–U sill. The outlet taps are capped, leaving the red overflow as the only outflow.",
    ),
    source_positions=(1, 3, 4, 5),
)
