from spatial_benchmark.dataset.authoring.difficulty import (
    AliasWitness,
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "Fitted asymmetric keyed stop next to the one-sided physical relief. Corner screw triplet ties rotation sense to the patio.",
        "Same screws, actual home reference, four unnumbered geometry marks with their candidate letters and all four proposed planter center locations.",
        "Actual inboard pivot, attached short cap and finite cross-sections. The same physical key makes association unambiguous. The rail spans 0.88–1.05 m and the planter 0.72–1.16 m: their vertical overlap stays at least 0.13 m after ±0.02 m per endpoint.",
    ),
    steps=(
        Step(
            "sense",
            "B2",
            ("v1", "v2"),
            "Asymmetric screw triplet registers the stop direction to the terrace.",
            AliasWitness(
                "Either fitted underside stop permits a different quarter-turn from the same keyed home. The pictured detachable rail cap is on the short attachment line. A physically compatible full-length cap would change the reachable annulus independently of stop handedness.",
                "Endpoint-only inspection wrongly accepts B because its interior collision lies away from both stopped poses. Reversing the fitted stop produces BD. Fitting the longer rail with the original stop removes D and leaves C.",
                "Asymmetric screw triplet registers the stop direction to the terrace.",
                True,
            ),
        ),
        Step(
            "extent",
            "B1",
            ("v2", "v3"),
            "Bind actual pivot, cap and planter cross section to the plan.",
        ),
        Step(
            "sweep",
            "Q",
            ("sense", "extent"),
            "Check closest approach over the complete permitted turn.",
        ),
    ),
    query_level=2,
    source_positions=(1, 2, 4),
    judgment=FinalJudgment(
        "swept_envelope",
        "Endpoint-only inspection wrongly accepts B because its interior collision lies away from both stopped poses. Reversing the fitted stop produces BD. Fitting the longer rail with the original stop removes D and leaves C.",
        "default key CD, alternate BD",
    ),
    packet_sha256="5c91712a289fc510548dbac3fa0cf7259f8b7e360e3464b86baef79a966f81fc",
)
