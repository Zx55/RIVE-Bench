"""Profile of the photographed evidence and required geometric judgments."""

from spatial_benchmark.dataset.authoring.difficulty import DifficultyProfile, Step

PROFILE = DifficultyProfile(
    packet_sha256="13128cd0e909d3a126035d191afa4b7d0ed67c654a89fd2b33af97ccd1070b0c",
    sources=(
        "The first exposed end and fixed plinth orient one partial view of the kiosk.",
        "The other white end and the measured rim select the same circular kiosk's front profile.",
        "The visitor positions are marked in the same floor grid and visible around the continuous body.",
    ),
    steps=(
        Step(
            "column",
            "B1",
            ("v1", "v2", "v3"),
            "Match and orient the same cylindrical kiosk by its three-slot asymmetric base.",
        ),
        Step(
            "endpoints",
            "I",
            ("column",),
            "Locate the two true surface endpoints as radius vectors in the registered floor plane.",
        ),
        Step(
            "both",
            "Q",
            ("endpoints", "v3"),
            "Require both endpoint sight lines to approach their local front surface rather than pass into the opaque circle first.",
        ),
    ),
    query_level=3,
    interfaces=("opaque cylindrical wall",),
    source_positions=(2, 3, 4),
)
