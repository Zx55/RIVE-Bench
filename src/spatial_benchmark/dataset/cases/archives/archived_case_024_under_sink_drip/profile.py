"""Private source graph for the depth and width grades."""

from spatial_benchmark.dataset.authoring.difficulty import DifficultyProfile, Step

PROFILE = DifficultyProfile(
    sources=(
        "The relative heights of the front lip against the level cabinet crossbar.",
        "The side lip against the level side rail, oriented by the orange front knob.",
        "The cabinet's front rail, support-post footprint, and four tub mouths.",
    ),
    source_positions=(1, 3, 4),
    packet_sha256="9ac008202130a6d19e4e32784e15494e2722a123abb12e5c6741d6445b3fb5f6",
    steps=(
        Step(
            "width",
            "B1",
            ("v1", "v3"),
            "Transfer the signed left to right crossfall to the tub frame.",
        ),
        Step(
            "depth",
            "B1",
            ("v2", "v3"),
            "Transfer the signed fore to aft grade using the shared brass clip.",
        ),
        Step(
            "descent",
            "I",
            ("width", "depth"),
            "Assemble the two downhill components of the plate.",
        ),
        Step(
            "catch",
            "Q",
            ("descent", "v3"),
            "Find the edge exit and test its vertical projection against the four mouths.",
        ),
    ),
    query_level=2,
    review_notes=(
        "The spare pan is in the same room on a separate worktop and slopes toward the opposite depth half.",
    ),
)
