"""Profile of the photographed evidence and required geometric judgments."""

from spatial_benchmark.dataset.authoring.difficulty import DifficultyProfile, Step

PROFILE = DifficultyProfile(
    packet_sha256="abbb9a8038372f1349bda00e703e8ae565ff8c1deee748480918ae3a01e35d9c",
    sources=(
        "Four physical eye markers define distinct transverse coordinates and heights on the approach rack.",
        "The longitudinal side view registers the pendant to the sash halfway along the corridor.",
        "The rear of the installed cassette gives each finite opening, with its visible reverse orientation.",
    ),
    steps=(
        Step(
            "match",
            "B1",
            ("v1", "v3"),
            "Turn the back view into approach orientation and identify the opening volume in each lane.",
        ),
        Step(
            "eye",
            "B1",
            ("v1", "v2"),
            "Tie the eye marks and pendant height to the same fixed floor and corridor depth.",
        ),
        Step(
            "visible",
            "Q",
            ("match", "eye"),
            "Trace each eye-to-pendant segment and test the sides and height of its installed window.",
        ),
    ),
    query_level=4,
    interfaces=("installed sash plane",),
    source_positions=(1, 3, 4),
)
