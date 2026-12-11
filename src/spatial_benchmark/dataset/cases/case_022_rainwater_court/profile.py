"""Evidence profile for the frozen rainwater court originals."""

from spatial_benchmark.dataset.authoring.difficulty import (
    AliasWitness,
    DifficultyProfile,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "Red and cream source sight-tube levels and the upper red sill.",
        "First pipe bank, visible continuity, and inlet and outlet tags.",
        "Middle bank with colored upper and lower tags on both sides of the opaque inspection cover.",
        "Final bank connecting the two outputs to the named receiver tanks.",
        "Both sill datums in one elevation with meter rulers.",
        "Arbor badge and inner upper edges of the lettered openings.",
        "Potting badge and corresponding inner upper edges.",
        "Uncovered crossover showing whether the two unlabeled pipe levels exchange.",
    ),
    steps=(
        Step(
            "supply_route",
            "B0",
            ("v1", "v2"),
            "Match each source identity to a physical pipe and read its visible tags.",
        ),
        Step(
            "overpass_route",
            "B2",
            ("supply_route", "v3", "v8"),
            "Use the bank's tag ranks and uncovered pipe-level exchange to bind its terminal pairs.",
            AliasWitness(
                "Pair the upper inlet to the upper outlet and the lower inlet to the lower outlet.",
                "The equal-level association selects B, C and D rather than A, C and D.",
                "The uncovered near survey shows a continuous front tracer changing levels.",
            ),
        ),
        Step(
            "tank_route",
            "B0",
            ("overpass_route", "v3", "v4", "v6", "v7"),
            "Follow each line to its receiver badge.",
        ),
        Step(
            "shared_datum",
            "B0",
            ("v1", "v5", "v6", "v7"),
            "Match the two photographed sill references through the common elevation.",
        ),
        Step(
            "receiver_levels",
            "I",
            ("tank_route", "shared_datum", "v1"),
            "Use connected water levels and the sill offset to recover both hidden surfaces.",
        ),
        Step(
            "submerged",
            "Q",
            ("receiver_levels", "v6", "v7"),
            "Check each whole opening by comparing its highest inner edge with its own water level.",
        ),
    ),
    query_level=1,
    interfaces=(
        "Upper supply court to lower receiver bays via the sill-height transfer",
    ),
    review_notes=(
        "The covered bank and unlabeled near survey carry distinct roles. Pipe banks are object connectivity.",
        "Transferring levels via a known sill offset is propagation, and the same top-edge relation applies to every option.",
    ),
    packet_sha256="1f5457ce095dda447f6465da86527ccd954308fc7e798b449061bd52ec144a34",
)
