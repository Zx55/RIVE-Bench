"""Profile of the photographed evidence and required geometric judgments."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    packet_sha256="dcbc2adda6977438eea1d91f139bc0e079e99e4cac3e0832e66a70e34ad92b7f",
    sources=(
        "The approach records the four eye positions and the door edges on the signed floor scales.",
        "The middle bay shows the installed screen from hinge to its engaged square seat.",
        "The back bay fixes the white tag against the same room origin.",
    ),
    steps=(
        Step(
            "align",
            "B1",
            ("v1", "v2", "v3"),
            "Match the graduated room axes across the framed approach, screen and tag crops.",
        ),
        Step(
            "installed",
            "I",
            ("align", "v2"),
            "Recover the occupied screen segment from the hinge and actually engaged latch.",
        ),
        Step(
            "door_crossing",
            "I",
            ("align", "v1", "v3"),
            "Intersect each eye-to-tag ray with the first jamb and test the finite opening.",
        ),
        Step(
            "panel_crossing",
            "I",
            ("installed", "v1", "v3"),
            "Test whether each fixed sight ray crosses the occupied screen segment.",
        ),
        Step(
            "query",
            "Q",
            ("door_crossing", "panel_crossing"),
            "Only retain positions that miss both finite obstructions.",
        ),
    ),
    query_level=4,
    judgment=FinalJudgment(
        kind="feasibility",
        shortcut="Use just one of the two finite blockers.",
        witness="A fails only the first opening and C fails only the latched screen.",
    ),
    interfaces=(
        "approach to latched conservatory",
        "latched conservatory to far white tag",
    ),
    source_positions=(2, 3, 4),
)
