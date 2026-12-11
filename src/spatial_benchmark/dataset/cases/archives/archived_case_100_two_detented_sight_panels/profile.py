"""Structural feature profile for the released physical evidence."""

from spatial_benchmark.dataset.authoring.difficulty import (
    AliasWitness,
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "Fixed sight and target bank",
        "Loose near apertures",
        "Near seated detent",
        "Loose far apertures",
        "Far rear-side key",
    ),
    steps=(
        Step(
            key="near",
            kind="B2",
            inputs=("v2", "v3"),
            claim="Bind the near cutout to its engaged detent.",
            alias=AliasWitness(
                alternative="Loose and fitted near detents remain possible.",
                effect="Answer changes from AD to AC",
                decisive_cue="Near seated detent",
                nonlocal_resolution=True,
            ),
        ),
        Step(
            key="far",
            kind="B1",
            inputs=("v4", "v5"),
            claim="Bind the cutouts to the marked rear-side key.",
            alias=None,
        ),
        Step(
            key="verdict",
            kind="Q",
            inputs=("v1", "near", "far"),
            claim="Apply the finite geometric verdict to each option.",
            alias=None,
        ),
    ),
    query_level=4,
    interfaces=("near detent", "far keyed face", "two depth gates"),
    topology="",
    review_notes=(),
    packet_sha256="452d9ababccc7f355f69af5151a41d768b7219d587a35988a8aeaa2737d28013",
    source_positions=(2, 3, 4, 5, 6),
    judgment=FinalJudgment(
        kind="feasibility",
        shortcut="Loose and fitted near detents remain possible.",
        witness="Answer changes from AD to AC",
        query_steps=(),
    ),
)
