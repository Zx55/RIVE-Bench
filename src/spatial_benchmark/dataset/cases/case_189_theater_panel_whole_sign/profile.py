from spatial_benchmark.dataset.authoring.difficulty import (
    AliasWitness,
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "Four marked stud positions, stage front sill and fixed location of the near and far panels.",
        "Asymmetric keyed hinge that identifies the installed face and slit endpoints in physical columns.",
        "Near window’s endpoints and the same nonreflective jamb anchors.",
        "Both edges of the green sign and a common rear wall baseline to infer its plane. The sign is shown from the area behind the panels.",
    ),
    steps=(
        Step(
            "rear",
            "B2",
            ("v1", "v2"),
            "Bind the far window and its reflection ambiguity to the installed hinge.",
            AliasWitness(
                "The inner panel’s left–right asymmetric slit looks mirrored when observed from the far aisle. A keyed left-corner hinge distinguishes its installed face. The outer panel is separate and can be reseated in another physically valid position.",
                "Using only the near window accepts BC. Using only the far window accepts CD. Mirroring the actual rear panel leads to B, while re-seating the front panel alone leads to CD. A through the rear opening is rejected by the near panel in the flipped scene.",
                "Bind the far window and its reflection ambiguity to the installed hinge.",
                True,
            ),
        ),
        Step(
            "front", "B1", ("v1", "v3"), "Bind the front gap in the fixed stage frame."
        ),
        Step(
            "sight",
            "J",
            ("rear", "front", "v4"),
            "Project the finite target into both physical panels.",
        ),
        Step(
            "visible", "Q", ("sight",), "Require all target rays to pass both openings."
        ),
    ),
    query_level=2,
    source_positions=(1, 2, 4, 5),
    judgment=FinalJudgment(
        "feasibility",
        "Using only the near window accepts BC. Using only the far window accepts CD. Mirroring the actual rear panel leads to B, while re-seating the front panel alone leads to CD. A through the rear opening is rejected by the near panel in the flipped scene.",
        "default key C, alternate B",
    ),
    packet_sha256="13433160cc03eb89e577015515fe839df8a0d46ec801b3615cb028dab35ef058",
)
