"""Private structural profile for a finite no-slip contact sweep."""

from spatial_benchmark.dataset.authoring.difficulty import (
    AliasWitness,
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "Small outer rim and calibration scale.",
        "Large outer rim and separate calibration scale.",
        "Keyed end-shoulder planes along the actual axle.",
        "Actual red seam at toe through the inspection pane, and shown initial sense.",
        "Paving plan with the same handed toe keys and the four circular paint patches.",
    ),
    steps=(
        Step(
            "stock",
            "B1",
            ("v1", "v2", "v3"),
            "Bind the calibrated stock radii to the actual measured axle end planes.",
        ),
        Step(
            "phase",
            "B2",
            ("v4", "v5"),
            "Register the true rolling ray and signed sense to the terrace chart.",
            AliasWitness(
                "The same roller can leave with the opposite sense or an unresolved mirrored start frame.",
                "The opposite sense visits only D.",
                "Both distinct toe keys and the actual arrow fix the signed relation.",
            ),
        ),
        Step(
            "radius",
            "I",
            ("stock",),
            "Extend the tapered contact line to its virtual apex and compute the small-rim orbit radius.",
        ),
        Step(
            "return",
            "I",
            ("radius",),
            "Translate one circumference of material roll into a finite signed ground arc.",
        ),
        Step(
            "traverse",
            "J",
            ("phase", "return"),
            "Transport that finite arc to the registered chart and test radial and bearing room.",
        ),
        Step(
            "patches",
            "Q",
            ("traverse",),
            "Determine which paint disk is entered within the material-return limit.",
        ),
    ),
    judgment=FinalJudgment(
        kind="swept_envelope",
        shortcut="Treat the roller's contact circle as a full revolution.",
        witness="B lies on the attained arc and A lies past the first return of the marked generator.",
    ),
    query_level=3,
    interfaces=("axial gauge to actual rims", "launch scope to wider paving chart"),
    packet_sha256="7cf1474c54c8ffa1209473c5e0b54e5231ba62be4e48fe121608500a4c7088e2",
    source_positions=(1, 2, 3, 4, 5),
)
