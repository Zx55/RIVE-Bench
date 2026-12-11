"""Bind an installed roof and test complete footprint containment."""

from spatial_benchmark.dataset.authoring.difficulty import (
    AliasWitness,
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "The actual underside view shows both keyed canopy sockets and its attached lock, roof rectangle and the fixed coloured column collars.",
        "The downward porch view shows all four complete mat footprints under the same distinct columns.",
    ),
    steps=(
        Step(
            "fitted_roof",
            "B2",
            ("v1",),
            "Identify the fitted physical canopy footprint and its planted column alignment.",
            AliasWitness(
                "The same canopy can fit the other empty receiver.",
                "The other receiver shifts the footprint toward A instead of B.",
                "Only one receiver carries the pin attached directly to the roof leaf.",
            ),
        ),
        Step(
            "cover",
            "Q",
            ("fitted_roof", "v2"),
            "Compare the whole mat with the vertical footprint of the identified roof.",
        ),
    ),
    query_level=1,
    source_positions=(1, 3),
    judgment=FinalJudgment("local"),
    packet_sha256="d905e6a5756afca8cc256f69bd7231f7cd4a2a465858ce206ce054cde6a896d9",
)
