"""Structural profile of two prong cabinet ports."""

from spatial_benchmark.dataset.authoring.difficulty import DifficultyProfile, Step

PROFILE = DifficultyProfile(
    packet_sha256="27e9efe5ee0eb69b1e928de9f69f8fba5abec4acd479eb1bbf6813e4e51b2049",
    sources=(
        "The open meter tray shows the keyed upright tester and both fixed pins relative to its face.",
        "The front panel shows which downward-view openings align with the pins in the keyed position.",
        "The rear panel and the pads share the same vertical frame and reveal remaining offsets.",
    ),
    steps=(
        Step(
            "tester",
            "I",
            ("v1",),
            "Identify the tester pin pair in the key-defined upright frame.",
        ),
        Step(
            "front",
            "B1",
            ("tester", "v2"),
            "Apply the fixed pair to each front opening without rotating the tester.",
        ),
        Step(
            "rear",
            "J",
            ("front", "v3"),
            "Require both pins to clear the farther openings and align with their pads.",
        ),
        Step(
            "answer",
            "Q",
            ("rear",),
            "Choose the bay in which both pins can reach the contacts.",
        ),
    ),
    query_level=2,
    interfaces=("tester tray", "front panel", "rear contacts"),
    topology="Transfer the rigid pin pair from the keyed face to both panel planes and follow the matched contacts. A misses at the rear, B misses at the front, D has an elevated rear slot. Only C is clear.",
    source_positions=(1, 2, 3),
)
