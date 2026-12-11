"""Minimal evidence dependency for the released packet."""

from spatial_benchmark.dataset.authoring.difficulty import (
    AliasWitness,
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "Detector at (0,-6), two channel centers at X=4",
        "Detector at (0,10), two channel centers at X=4",
        "Recessed hood bounds in the same XY plan",
        "Observation wall at X=6 / finite aperture",
        "Station eye marks",
        "Installed two-slot shutter at X=3",
    ),
    steps=(
        Step(
            "pairs",
            "J",
            ("v1", "v2"),
            "Enumerate four positive-forward channel intersections.",
        ),
        Step(
            "hood",
            "B2",
            ("pairs", "v3"),
            "Resolve the detector-channel assignments against the recessed placement bounds.",
            AliasWitness(
                "Guess the two lower channels",
                "BD rather than AB",
                "The separate hood fixes the admissible intersection.",
                nonlocal_resolution=True,
            ),
        ),
        Step(
            "rays",
            "J",
            ("hood", "v4", "v5", "v6"),
            "Project each station ray through both measured crossing planes.",
        ),
        Step("verdict", "Q", ("rays",), "Check both the shutter gap and wall slot."),
    ),
    query_level=4,
    interfaces=(
        "first channel bank",
        "second channel bank",
        "placement hood",
        "shutter with two separated openings",
        "wall opening",
    ),
    packet_sha256="89e2349881122de1229e3970b2ac8fce1e53101e123efaa7462256b8f82ebb60",
    source_positions=(1, 2, 4, 5, 6, 7),
    judgment=FinalJudgment(
        "feasibility",
        shortcut="Check the rear wall and omit the mounted shutter",
        witness="Rear-wall-only gives ABC. Shutter-only gives ABD. Both give AB.",
    ),
)
