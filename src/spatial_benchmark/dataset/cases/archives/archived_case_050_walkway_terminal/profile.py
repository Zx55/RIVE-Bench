"""Structural profile of the two observed physical walkway halves."""

from spatial_benchmark.dataset.authoring.difficulty import DifficultyProfile, Step

PROFILE = DifficultyProfile(
    packet_sha256="3233b894cd304cca778aa6465ee5a96bc73e18edfaf90a93f5b9be02042c7e6e",
    sources=(
        "The first frame shows which rimmed joint the plain green start reaches.",
        "The other frame shows both distinct rimmed joints and their separate paths.",
    ),
    steps=(
        Step(
            "matched",
            "B0",
            ("v1", "v2"),
            "Trace the green start to its intact collar and match its center and brass rim in the other frame.",
        ),
        Step(
            "end",
            "Q",
            ("matched",),
            "Follow the connected walkway to its terminal pad.",
        ),
    ),
    query_level=1,
    interfaces=("one common fixed collar",),
    source_positions=(2, 3),
)
