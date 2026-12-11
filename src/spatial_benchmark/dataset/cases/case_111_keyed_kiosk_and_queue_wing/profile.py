"""The shortest source-only proof binds two independently fitted parts."""

from spatial_benchmark.dataset.authoring.difficulty import (
    AliasWitness,
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "The detached actual white arc and shaped local indexing key on the curved sleeve.",
        "The site datum and two valid collar seats, with the engaged sleeve shaft key.",
        "The unmarked kiosk canopy hides the stripe and registers the four observer studs; the fixed awning hides the wing seats.",
        "The fixed-axis wing fixture photographed beneath the awning, showing both seats and the actual fitted wing's width and faces.",
    ),
    steps=(
        Step(
            "sleeve_seat",
            "B2",
            ("v2",),
            "Select the physically engaged quarter-turn seat relative to the anchored room axis.",
            AliasWitness(
                "The same sleeve lug engages the other matched quarter-turn seat.",
                "Turning only the sleeve changes the whole-stripe result from B to C.",
                "The engaged black collar lug and the fore/aft room datum resolve the fit.",
                True,
            ),
        ),
        Step(
            "registered_arc",
            "J",
            ("v1", "sleeve_seat"),
            "Recover the actual installed stripe arc from its independently manufactured bearing and fitted seat.",
        ),
        Step(
            "wing_seat",
            "B2",
            ("v4",),
            "Bind the opaque wing to the active recessed base socket in the site frame.",
            AliasWitness(
                "The same wing assembles through the second physically matched slot under the awning.",
                "Moving only the wing makes A visible throughout, giving AB.",
                "The installed wing and its paired machined socket are visible below the awning.",
                True,
            ),
        ),
        Step(
            "whole_stripe",
            "Q",
            ("registered_arc", "wing_seat", "v3"),
            "Test the circular front support and full ray fan against the finite wing.",
        ),
    ),
    source_positions=(1, 2, 4, 5),
    review_notes=(
        "Changing only the loose sleeve's patterned arc or changing only the seated index changes B to C.",
        "Changing only the wing socket or changing only A's floor stud changes B to AB.",
    ),
    interfaces=("opaque kiosk curvature", "opaque queue wing"),
    query_level=3,
    judgment=FinalJudgment(
        "interior_events",
        "Both ends clear for A but the interior ray crosses the finite wing.",
        "public B, endpoint shortcut AB, quarter-turn control C",
    ),
    packet_sha256="fc5e1e860f3e1fc43197302ebea2f194f31045cabf119555b30dd4decb936ed0",
)
