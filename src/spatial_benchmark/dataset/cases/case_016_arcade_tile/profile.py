"""Evidence profile for the frozen arcade direction tile originals."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "Detached tile, opposite ears, two bores, and painted arrow.",
        "Empty recess, two ear pockets, locator post, and permanent corner inlays.",
        "Covered recess, the same corner inlays, and four ceramic disks.",
    ),
    steps=(
        Step(
            "ear_poses",
            "I",
            ("v1", "v2"),
            "Use ear and pocket positions to retain the two opposite turns.",
        ),
        Step(
            "bore_poses",
            "I",
            ("v1", "v2"),
            "Determine the turns allowed by the visible bore positions and locator post.",
        ),
        Step(
            "installed_turn",
            "J",
            ("ear_poses", "bore_poses"),
            "Keep the single quarter-turn position compatible with both fit constraints.",
        ),
        Step(
            "court_arrow",
            "B1",
            ("installed_turn", "v1", "v2", "v3"),
            "Carry the installed arrow direction through the ordered triangle and dot marks.",
        ),
        Step(
            "pierced_disk",
            "Q",
            ("court_arrow", "v3"),
            "Test the forward ray against the photographed ceramic disks.",
        ),
    ),
    query_level=1,
    judgment=FinalJudgment(
        kind="local",
        shortcut="Extend the detached arrow toward screen-right in the courtyard.",
        witness="Screen-right selects Blue, while the sole seated turn points toward Red.",
    ),
    packet_sha256="0fabb5f6d7b81f0d40d8ce7d99db20d0dd11f87e8a5912b9fcb0fa31deec4eef",
    source_positions=(1, 2, 3),
)
