"""Pre-evaluation structural difficulty and original evidence positions."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    packet_sha256="43ed5451bb4e0637f4e73c54d97455f14e6a670cf8ae325f2e20480473993763",
    sources=(
        "The loose blue cover shows four apertures and its open orientation.",
        "The loose ochre cover shows four apertures and its open orientation.",
        "The installed frame identifies which keyed hinge is on each perpendicular axis.",
        "The fixed face shows the four lettered openings in the common grid.",
    ),
    steps=(
        Step(
            "fold_blue",
            "I",
            ("v1", "v3"),
            "Move the blue apertures into the closed frame using the installed blue hinge.",
        ),
        Step(
            "fold_ochre",
            "I",
            ("v2", "v3"),
            "Move the ochre apertures into the closed frame using the installed ochre hinge.",
        ),
        Step(
            "overlap",
            "J",
            ("fold_blue", "fold_ochre"),
            "Intersect the independently moved aperture sets of the closed covers.",
        ),
        Step(
            "ports",
            "Q",
            ("overlap", "v4"),
            "Check the four fixed lettered openings against the resulting aperture set.",
        ),
    ),
    query_level=4,
    judgment=FinalJudgment("local"),
    interfaces=("two perpendicular hinge axes", "straight-through aperture overlap"),
    review_notes=(
        "Reversing the installed hinges leaves the two loose covers, the lettered face and the service spare unchanged. The alternate world gives B instead of AC.",
        "Blue alone gives ACD; ochre alone gives ABC. A marked ray must pass straight through both closed covers.",
    ),
    source_positions=(1, 2, 3, 5),
)
