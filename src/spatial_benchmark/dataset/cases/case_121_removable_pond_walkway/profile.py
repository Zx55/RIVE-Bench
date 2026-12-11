"""Structural profile of removable pond walkway."""

from spatial_benchmark.dataset.authoring.difficulty import DifficultyProfile, Step

PROFILE = DifficultyProfile(
    packet_sha256="26060b67ef64ca1ac11875f674fdab2671ebea2ad1402fb0fe2666048909dd91",
    sources=(
        "The feet-up plank shows the triangular front peg and the signed offset to the round rear foot.",
        "The dock plan shows whether the round far cups have the correct offset from the front sockets.",
        "The low bank view compares the elevations of both bearing cups.",
    ),
    steps=(
        Step(
            "plank",
            "I",
            ("v1",),
            "Recover the paired feet and the across-pond orientation fixed by the front key.",
        ),
        Step(
            "pairs",
            "B1",
            ("v2", "v3"),
            "Associate the dock-plan sockets with the paired elevation witnesses at each crossing.",
        ),
        Step(
            "seat",
            "J",
            ("plank", "pairs"),
            "Reverse the lateral offset when turning the plank feet down, then compare the fitted offset and cup heights.",
        ),
        Step(
            "answer", "Q", ("seat",), "Identify crossings where both feet seat flush."
        ),
    ),
    query_level=4,
    interfaces=("plank issue area", "near pond coping", "far pond coping"),
    topology="Turn the plank feet down with the front key facing across the pond. A and C match the resulting lateral offset, but C's far cup is raised. B and D match the unflipped offset.",
    source_positions=(1, 3, 4),
)
