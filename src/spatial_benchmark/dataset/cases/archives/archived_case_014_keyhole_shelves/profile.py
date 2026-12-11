"""Reviewed evidence dependencies of the keyhole shelf release."""

from spatial_benchmark.dataset.authoring.difficulty import DifficultyProfile, Step


PROFILE = DifficultyProfile(
    sources=(
        "The overview registers the four shelf names and the fixed blue and amber side stops.",
        "The left detail shows each screw head and its actual left opening through a narrow slot.",
        "The right detail shows the corresponding opening offset and direction on the other end.",
    ),
    steps=(
        Step(
            "rows",
            "B1",
            ("v1", "v2", "v3"),
            "Register the two bracket photos to the same named shelves and sideways direction.",
        ),
        Step(
            "windows",
            "I",
            ("rows",),
            "Recover the sideways shift range where each retaining head can pass through its round opening.",
        ),
        Step(
            "release",
            "Q",
            ("windows", "v1"),
            "Find the shelf with one unobstructed slide that reaches both release ranges before the side stop.",
        ),
    ),
    source_positions=(1, 2, 4),
    query_level=2,
    packet_sha256="498bf273358636412ce885ed162a75c0737e6e804d963d57e62749da25ae578c",
    review_notes=(
        "Two wrong shelves need sideways moves in the same direction at both ends, but their release ranges are disjoint.",
        "Symmetric decorative fascia circles on Cedar could be mistaken for the unequal rear brackets.",
        "The high overview and the high Cedar fascia shot are eclipsed from the actual rear openings by the shelf boards.",
    ),
)
