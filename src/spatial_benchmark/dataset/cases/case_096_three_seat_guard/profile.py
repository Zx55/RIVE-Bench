"""Score the fitted screw registration and guard plane inference."""

from spatial_benchmark.dataset.authoring.difficulty import (
    AliasWitness,
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    packet_sha256="4fce825088fe2048334b7a3de6f7ba368c4c3ab57152573c000512307c286850",
    sources=(
        "The two screw travel signs and magnitudes appear on their measured guides.",
        "The slot signatures register each screw to the correct installed front support and turn arrow.",
        "The initial base, two front support tops and fixed rear ball are visible together.",
        "The high-side entry arrows, stops and fitted dowel pitch fix the lanes and identify the carrier with a guided rise.",
        "The four matching crate bodies show their upper edges relative to the fixed base.",
        "Two independently visible guide profiles and their dowel pitches reveal the carrier crest.",
    ),
    steps=(
        Step(
            "hand",
            "B1",
            ("v1", "v2"),
            "Fit each signed travel to the correct mounted support.",
        ),
        Step(
            "rise",
            "I",
            ("hand", "v3"),
            "Bound both new front support heights from idle height and one-step travel.",
        ),
        Step(
            "plane",
            "J",
            ("rise", "v3"),
            "Reconstruct the one plane constrained by the two changed heights and fixed rear support.",
        ),
        Step(
            "fit_guide",
            "B2",
            ("v4", "v6"),
            "Match D's captive two-dowel saddle to the side profile with the same spacing.",
            AliasWitness(
                "The fitted saddle could use a physically compatible shallow rise.",
                "D would clear, changing A to AD.",
                "The matching narrow-pitch profile has the higher crest in the fitted world.",
            ),
        ),
        Step(
            "query",
            "Q",
            ("plane", "fit_guide", "v4", "v5"),
            "Compare the adjusted guard with each finite crate over its continuous piecewise-affine carrier profile.",
        ),
    ),
    query_level=4,
    judgment=FinalJudgment(
        kind="swept_envelope",
        shortcut="Compare the unraised cart heights at entry and stop.",
        witness="D clears both route ends but touches the guard at the fitted guide's crest.",
        query_steps=(),
    ),
    interfaces=("adjuster mount to idle support survey", "rear survey to lanes"),
    source_positions=(2, 3, 4, 5, 6, 7),
)
