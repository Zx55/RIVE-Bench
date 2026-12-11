"""Private structural profile of the nested hydraulic and walking routes."""

from spatial_benchmark.dataset.authoring.difficulty import DifficultyProfile, Step

PROFILE = DifficultyProfile(
    packet_sha256="55b979d4fc95397e579d0f702141ebf5ce798b55177328c0ee4f0e62e126bc03",
    sources=(
        "The plan model shows which basin insets meet each numbered covered slot.",
        "The first three numbered arch samples show their sills relative to the datum studs.",
        "The remaining three samples give the alternate water routes and sills.",
        "The walkway mock-up places each inset span on its actual route and locates the white start.",
        "The gauge reveals the black held line relative to the same pitch marks.",
    ),
    steps=(
        Step(
            "sills",
            "B0",
            ("v1", "v2", "v3"),
            "Use the printed gate numbers to associate each observed sill with its basin pair.",
        ),
        Step(
            "wet_edges",
            "I",
            ("sills", "v5"),
            "Identify the connections below the shared held line.",
        ),
        Step(
            "wet_basins",
            "I",
            ("wet_edges",),
            "Trace through eligible slots from the inlet to recover the flooded component.",
        ),
        Step(
            "viable",
            "B0",
            ("wet_basins", "v4"),
            "Use the matching basin insets to transfer the flooded state to each walking span.",
        ),
        Step(
            "pads",
            "Q",
            ("viable",),
            "Determine which pads stay reachable along the dry pedestrian graph.",
        ),
    ),
    query_level=3,
    interfaces=(
        "span from the white start to the upper junction",
        "transfer span between the upper and lower junctions",
        "span from the lower junction to pad B",
    ),
    topology="Determine which alternate entrance branch and junction exits survive flooding.",
    review_notes=(
        "One low arch connects two basins outside the inlet component. Thresholding alone cannot decide wetness.",
    ),
    source_positions=(1, 2, 3, 4, 5),
)
