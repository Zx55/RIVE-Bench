"""Profile of the photographed evidence and required geometric judgments."""

from spatial_benchmark.dataset.authoring.difficulty import DifficultyProfile, Step

PROFILE = DifficultyProfile(
    packet_sha256="7362609bd01fa8c814befa772eb0782c7e835f1a0f3508d1f03d1ed20a31374f",
    sources=(
        "The removable archive shelf, opening and marked observer floor positions use the same ruler origin.",
        "The teal sighting stand exposes the eye cup and the open forward aperture.",
        "The rust sighting stand contributes a second independent bearing.",
    ),
    steps=(
        Step(
            "bind",
            "B1",
            ("v1", "v2", "v3"),
            "Read signed coordinates against the matching fixed floor indexes in the three rooms.",
        ),
        Step(
            "tag",
            "J",
            ("bind", "v2", "v3"),
            "Intersect the two forward bearings paired to the actual open sighting stands.",
        ),
        Step(
            "test",
            "Q",
            ("tag", "v1"),
            "Trace each candidate sight line and check that it clears both the shelf and the jamb.",
        ),
    ),
    query_level=4,
    interfaces=(
        "installed jamb",
        "shelf cross-section",
    ),
    review_notes=(
        "Hold the rust bearing and change the teal front reading from 6 to 7, or hold the teal bearing and change the rust front reading from 14 to 16. Either completion changes B to AB.",
    ),
    source_positions=(1, 3, 4),
)
