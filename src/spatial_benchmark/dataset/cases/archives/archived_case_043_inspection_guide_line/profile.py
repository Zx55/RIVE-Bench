"""Match the fixture references and extend a unique sightline."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    Step,
)

PROFILE = DifficultyProfile(
    packet_sha256="bbdd949279d464221a4dfd5cc3638fdc1c598794a246a350517d261e1bcf1e9a",
    sources=(
        "The red pin and both ends of the installed turquoise slit.",
        "The far socket row positioned against the shared bolts and blue seam.",
    ),
    source_positions=(2, 3),
    steps=(
        Step(
            "rail",
            "B0",
            ("v1", "v2"),
            "Locate the same pair of visible corner bolts and the shared blue seam.",
        ),
        Step(
            "extend",
            "I",
            ("rail", "v1"),
            "Extend the unique ray through the red pin center and the midpoint of the turquoise gap.",
        ),
        Step(
            "choose",
            "Q",
            ("extend", "v2"),
            "Select the nearest socket along the registered rail.",
        ),
    ),
    query_level=1,
    interfaces=("guide bench to socket rail",),
)
