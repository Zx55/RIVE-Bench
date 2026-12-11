"""Evidence profile for the frozen reading-room originals."""

from spatial_benchmark.dataset.authoring.difficulty import (
    AliasWitness,
    DifficultyProfile,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "Duck center in the open chest, front strap, rear hinges, and organizer marks.",
        "Transit chest directly above the pale dotted runner.",
        "Parked chests, runner endpoints, straps and hinges, and fixed floor inlays.",
        "Reversed floor chart with fixed inlays, runners, and lettered panels.",
    ),
    steps=(
        Step(
            "duck_offset",
            "I",
            ("v1",),
            "Read the duck center relative to the chest's signed front and rear.",
        ),
        Step(
            "receiving_chest",
            "B2",
            ("v2", "v3"),
            "Bind the transit chest to the parked chest at the end of its runner.",
            alias=AliasWitness(
                alternative="Bind the duck to the matching-looking chest in the other alcove.",
                effect="The matched other-runner completion projects to C instead of D.",
                decisive_cue="The pale dotted runner beneath the transit chest ends at just one parked chest.",
            ),
        ),
        Step(
            "parked_pose",
            "B1",
            ("receiving_chest", "v3"),
            "Use the strap and hinges to fix the signed heading of the selected chest.",
        ),
        Step(
            "floor_frame",
            "B1",
            ("v3", "v4"),
            "Register the exposed floor chart through the reversed view using the fixed inlays.",
        ),
        Step(
            "parked_duck",
            "I",
            ("duck_offset", "parked_pose", "floor_frame"),
            "Transfer the fixed organizer point into the final floor chart.",
        ),
        Step(
            "panel",
            "Q",
            ("parked_duck", "v4"),
            "Test which panel contains the vertical projection of the duck center.",
        ),
    ),
    query_level=1,
    interfaces=("Patterned runner into the receiving alcove",),
    packet_sha256="b594447272991e8237ce4b073f135f8d18d3f184e78524d6bdaf85d27d3bd5f2",
)
