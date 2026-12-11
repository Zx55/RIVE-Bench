"""Shortest reviewed inference from the sufficient originals."""

from spatial_benchmark.dataset.authoring.difficulty import (
    AliasWitness,
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    packet_sha256="ae07db07289eaac67d51dfd9375b85f0c2abc520c44ef74c86826e44fc5fa043",
    sources=(
        "The tray labels and front supports distinguish the removed prop under C from D's floor-connected pedestal.",
        "The rear view traces the two isolated steel runners from the tray sockets through their over-under crossing to the heel collars.",
        "The floor-height view shows one heel resting at the datum and a gap under the other heel.",
    ),
    steps=(
        Step(
            "striped",
            "I",
            ("v1",),
            "Bind C to the removable prop and D to the independent stand.",
        ),
        Step(
            "assign",
            "B2",
            ("v1", "v2"),
            "Trace the physically joined runner from each tray to a collar.",
            alias=AliasWitness(
                "The interchangeable heel sleeve colors suggest the straight pairing.",
                "The grounded and suspended trays exchange roles under the straight pairing.",
                "The rear shot resolves the crossed structural pairing using the actual joints.",
            ),
        ),
        Step(
            "contact",
            "J",
            ("assign", "v3"),
            "Bind each heel collar to its planted or suspended condition.",
        ),
        Step(
            "answer",
            "Q",
            ("striped", "contact"),
            "After removing the prop, test which stand paths still meet the floor.",
        ),
    ),
    query_level=2,
    interfaces=("tray fascia", "runner connection", "floor contact"),
    judgment=FinalJudgment("feasibility"),
    source_positions=(1, 3, 4),
)
