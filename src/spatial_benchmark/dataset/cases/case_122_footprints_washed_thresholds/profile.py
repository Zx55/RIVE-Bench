"""Structural profile of footprints across washed thresholds."""

from spatial_benchmark.dataset.authoring.difficulty import DifficultyProfile, Step

PROFILE = DifficultyProfile(
    packet_sha256="176ff8fb1afde19bc84d6ad2e95e15c1a3cb7faedab7dd7eedeb1e52a013d0b5",
    sources=(
        "The wet porch establishes the interrupted tread's heel and toe and the outgoing track at the striped mat.",
        "The first floor view matches the prints emerging from the cleaning strips to the near side of the threshold lanes.",
        "The wing view shows the toes on the exit side and the door stops that actually leave passage.",
    ),
    steps=(
        Step(
            "tread",
            "I",
            ("v1",),
            "Recover the uniquely interrupted tread and toe direction at the striped mat.",
        ),
        Step(
            "track",
            "B1",
            ("tread", "v2"),
            "Match that sole beyond room wash zones and preserve each trail's toe direction.",
        ),
        Step(
            "door",
            "J",
            ("track", "v3"),
            "Associate the continuations with actual open exit thresholds.",
        ),
        Step(
            "answer",
            "Q",
            ("door",),
            "Identify exits reached by an outward matching trail.",
        ),
    ),
    query_level=4,
    interfaces=("striped porch", "washed shared tribunal", "exit thresholds"),
    topology="Identify the same tread including the blank outer block. Follow its direction through the paired near threshold markings. A heads back in, C has another sole and a closed threshold, and B and D continue outward.",
    source_positions=(1, 2, 3),
)
