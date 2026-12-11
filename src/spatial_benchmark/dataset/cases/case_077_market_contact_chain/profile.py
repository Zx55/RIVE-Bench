"""Structural profile of the visible downward contact graph."""

from spatial_benchmark.dataset.authoring.difficulty import (
    AliasWitness,
    DifficultyProfile,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "The front of each tray displays its color and the front cap of its runner.",
        "The reversed rear view shows the same cap fasteners and the presence or absence of each downward pad contact.",
        "The paving-level view shows the dark foot grounded and the pale foot suspended.",
    ),
    steps=(
        Step(
            "tray_runner",
            "B1",
            ("v1", "v2"),
            "Register each tray's runner using both corresponding cap fastener patterns.",
        ),
        Step(
            "bearing_contacts",
            "B2",
            ("v2", "tray_runner"),
            "The outer rear pads stop short while the nearer two reach their runners.",
            AliasWitness(
                "The dark outer pad aligns with the runner in the oblique crop and could appear to touch it.",
                "That mistaken contact would also allow the green tray's path.",
                "The direct rear original exposes the red gap behind that pad.",
            ),
        ),
        Step(
            "grounded_supports",
            "I",
            ("v2", "v3"),
            "Register each rear ledger to its own visible upright and distinguish the foot in contact with the paving.",
        ),
        Step(
            "support_paths",
            "Q",
            ("bearing_contacts", "grounded_supports"),
            "Test each tray's downward contact path after the red trestle is removed.",
        ),
    ),
    query_level=3,
    source_positions=(1, 3, 4),
    packet_sha256="491cfb4f3c125f52323cf7f0385e2a1bb64f0813b90d1c7a0ad81f8ff4b66b0f",
)
