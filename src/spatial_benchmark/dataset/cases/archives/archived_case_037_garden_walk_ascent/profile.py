"""Reviewed evidence dependencies of the garden-walk ascent."""

from spatial_benchmark.dataset.authoring.difficulty import DifficultyProfile, Step


PROFILE = DifficultyProfile(
    sources=(
        "The level entrance photograph registers each colored path edging to its sign.",
        "The first profile shows the four graded paths up to the shared limestone landing.",
        "The second profile shows the remaining grades from the same landing and lantern toward the gazebo.",
    ),
    steps=(
        Step(
            "registration",
            "B1",
            ("v1", "v2", "v3"),
            "Join each named path's first and second halves by its edging at the shared limestone landing.",
        ),
        Step(
            "changes",
            "I",
            ("registration",),
            "Recover the signed height changes across successive grade joints at the shared scale.",
        ),
        Step(
            "ascent",
            "Q",
            ("changes", "v1"),
            "Add positive changes for each route and choose the smallest total ascent.",
        ),
    ),
    source_positions=(1, 2, 3),
    query_level=2,
    packet_sha256="945ca43338b9967f86bfa2b2324ce7e0b197e5553c2a0ea6d31dc7ef6cb78fcd",
    review_notes=(
        "The short last photograph emphasizes Linden's shallow start while its large later ascent remains offscreen.",
        "Willow has the fewest climbs and Alder is lowest at its highest point.",
        "Every route has the same start, landing and finish elevation, so net change is identical.",
    ),
)
