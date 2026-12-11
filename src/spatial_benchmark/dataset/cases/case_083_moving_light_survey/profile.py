"""Two matched shadow projections and a separate metric ranking."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "Both lamp stops and their registered floor and receiver origins.",
        "The round finial's projected center on the turquoise-stop receiver.",
        "The same silhouette's independent position at the rust stop.",
        "The registered positions of five floor sockets.",
    ),
    source_positions=(1, 2, 3, 4),
    packet_sha256="c6dc4f9f72c586b05b7a71c336e9a457cc6638d641d315a8ead71cf60a00f225",
    steps=(
        Step(
            "match",
            "B0",
            ("v1", "v2", "v3"),
            "Match each shadow photo to the lamp stop of the same color and identify the round silhouette.",
        ),
        Step(
            "register",
            "B1",
            ("match", "v1", "v2", "v3", "v4"),
            "Orient the transverse coordinate from the shared blue seam and asymmetric brass side.",
        ),
        Step(
            "rays",
            "I",
            ("register", "v1", "v2", "v3"),
            "Project each observed shadow center from its corresponding lamp toward the floor survey.",
        ),
        Step(
            "hidden",
            "J",
            ("rays", "v2", "v3"),
            "Intersect the two different observed bearings to constrain the same hidden finial center.",
        ),
        Step(
            "rank",
            "Q",
            ("hidden", "v4"),
            "Compare each candidate's distance to the hidden center with the striped reference distance.",
        ),
    ),
    query_level=2,
    interfaces=(
        "light-stop rail to shadow receiver",
        "receiver to surveyed floor patch",
    ),
)
