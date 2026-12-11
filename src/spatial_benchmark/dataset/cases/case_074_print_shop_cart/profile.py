"""Private structural difficulty graph for the print cart."""

from spatial_benchmark.dataset.authoring.difficulty import DifficultyProfile, Step


PROFILE = DifficultyProfile(
    sources=(
        "A teal print stroke appears through a grip in the orange panel.",
        "A level side view puts the plum handle between two visible heights of the near panel edge.",
        "A cream print stroke appears through a grip in the same teal panel.",
        "An orthographic overhead view shows the neutral panel caps, sideways handle projection, floor stop, and rail ends in one planar chart.",
    ),
    steps=(
        Step(
            "teal",
            "B0",
            ("v1", "v3"),
            "Identify the continuous teal print as the intermediary between the other two panels.",
        ),
        Step(
            "order",
            "I",
            ("teal",),
            "Recover the complete signed panel order by composing the two depth relations from the side named in the question.",
        ),
        Step(
            "collision",
            "Q",
            ("order", "v2", "v4"),
            "Combine the horizontal sweep with the side-view height overlap to locate the collision.",
        ),
    ),
    query_level=2,
    packet_sha256="fcda8a636d2a4a3d755aabd020a30f517a5299cc1cc14c6edbefa946210e4d5e",
    review_notes=(
        "The white stop signs the direction of the reverse run.",
        "A repeated-color shortcut gives teal, which lies ahead of the handle throughout the reverse roll.",
        "The side photograph verifies the shared height without exposing panel colors.",
    ),
)
