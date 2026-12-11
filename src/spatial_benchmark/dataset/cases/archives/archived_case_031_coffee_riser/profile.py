"""The shortest reviewed registration and whole-cap containment."""

from spatial_benchmark.dataset.authoring.difficulty import (
    AliasWitness,
    DifficultyProfile,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "The riser's worn foot impressions by the sink, plus the four flush caps.",
        "The underside of the tipped riser with complete feet and opening.",
    ),
    source_positions=(1, 2),
    packet_sha256="f6af1ba6a2ff23fef2de7988cc47ecc858e09f3ad9e405e236f70ff4c83d48cd",
    steps=(
        Step(
            "register_base",
            "B2",
            ("v1", "v2"),
            "Place the complete foot pattern over the old impressions in the unique compatible heading.",
            AliasWitness(
                "The other mark cluster appears to fit a half-turn of the same stand.",
                "That heading would place the opening over the blue cap.",
                "The asymmetric foot registers to the one inboard stain beside the sink.",
            ),
        ),
        Step(
            "whole_cap",
            "Q",
            ("register_base", "v1"),
            "Compare the four complete circles to the restored rectangular opening.",
        ),
    ),
    query_level=1,
    review_notes=(
        "The adjacent counter carries a competing spill and old set of rings.",
        "The ochre cap's center is inside the opening while one edge projects beyond it.",
    ),
)
