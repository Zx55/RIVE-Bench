"""Structural profile of three way rail distributor."""

from spatial_benchmark.dataset.authoring.difficulty import (
    AliasWitness,
    DifficultyProfile,
    Step,
)

PROFILE = DifficultyProfile(
    packet_sha256="73f21e4d6f4d4fa1bbfc36d808b18ae47d6af6c6634b98172f02f86deb6bf1b4",
    sources=(
        "The input side shows the stop selected by the motor and the keyed slot along its shaft.",
        "The rear side registers the guide bracket and its asymmetric return arm.",
        "The low track view separates the isolated crossing levels.",
        "The terminal view traces the rails beyond the far assembly to their named bins.",
    ),
    steps=(
        Step(
            "coupling",
            "B2",
            ("v1", "v2"),
            "Register the selector lever across the separator by its one-ring key.",
            AliasWitness(
                "Flipping the flat key to the opposite side mirrors the applied guide command.",
                "The primary cart would enter the alternate outer route.",
                "The flat lug and return arm are offset on only the pictured side.",
                True,
            ),
        ),
        Step(
            "split",
            "I",
            ("v3",),
            "Recover the lower rail continuation independently of the apparent crossing in plan.",
        ),
        Step(
            "combine",
            "J",
            ("coupling", "split"),
            "Trace each input independently along its fixed tongue and connected track.",
        ),
        Step(
            "label",
            "B1",
            ("combine", "v4"),
            "Bind the distal rails to their lettered collection bins.",
        ),
        Step("answer", "Q", ("label",), "List bins reached by at least one cart."),
    ),
    query_level=4,
    interfaces=("motor area", "coupled switch", "service underpass", "outlet bank"),
    topology="Match the shaft across the machine by its single-key mounting and follow the two active tongues. The third cart stays on the lower rail rather than joining at the crossing.",
    source_positions=(1, 2, 4, 5),
)
