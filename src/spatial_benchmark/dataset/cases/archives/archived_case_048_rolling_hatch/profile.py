"""Structural profile of the indexed axial span and swept radial quarter-mesh."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    packet_sha256="13f0315d7677bade7d10900caff7d90dbf7b7294bc7aec0a3c68907c330e6d9f",
    sources=(
        "The long hinge scale locates the hatch span and each bracket's x position.",
        "The end face shows the active rest side, stop and measured leaf length.",
        "The keyed side rack gives signed depth relative to the hinge.",
        "The separate keyed front rack gives the heights of the same points.",
    ),
    steps=(
        Step(
            "brackets",
            "B0",
            ("v1", "v3", "v4"),
            "Match the three tip coordinates using the repeated bracket letters.",
        ),
        Step(
            "depth_frame",
            "B1",
            ("brackets", "v2"),
            "Carry the signed bracket depths into the hinge cross section, preserving the side of the leaf's rest position.",
        ),
        Step(
            "envelope",
            "I",
            ("v1", "v2"),
            "Recover the finite axial span and the full quarter sector up to the upper stop.",
        ),
        Step(
            "safe",
            "Q",
            ("depth_frame", "envelope"),
            "Test the coupled axial and radial contact conditions over the sweep.",
        ),
    ),
    judgment=FinalJudgment(
        kind="swept_envelope",
        shortcut="Check only the leaf at the upper stop.",
        witness="Bracket A lies inside the swept radial sector over the leaf's axial span and collides before the stop.",
    ),
    query_level=3,
    review_notes=(
        "Checking only the upper-stop pose misses a contact within the swept sector.",
    ),
    source_positions=(1, 2, 3, 5),
)
