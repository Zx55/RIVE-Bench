"""Two independent reconstructed bearings converge on the target state."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "Calibrated sighting from the labeled elevated pier L across the fixed pane.",
        "Independent calibrated sighting of the ring from elevated pier R.",
        "One registered plan of both raised piers, the lower viewing positions and the open jambs.",
    ),
    packet_sha256="f56e650a728a8f209d2465a30ec6ae823a3a9928333e7e1a6114335e40ec8004",
    source_positions=(1, 3, 4),
    steps=(
        Step(
            "left_ray",
            "I",
            ("v1", "v3"),
            "Recover the left high-pier bearing in the shared pane and floor frame.",
        ),
        Step(
            "right_ray",
            "I",
            ("v2", "v3"),
            "Independently recover the right high-pier bearing in that frame.",
        ),
        Step(
            "target",
            "J",
            ("left_ray", "right_ray"),
            "Intersect the two nonparallel rays to locate the actual suspended ring. Preserving either bearing alone admits a different physical ring state with answer D.",
        ),
        Step(
            "viewing",
            "Q",
            ("target", "v3"),
            "Evaluate each lower eye ray at both finite jamb faces.",
        ),
    ),
    query_level=2,
    interfaces=("Ruled observation pane", "Opaque doorway jambs"),
    judgment=FinalJudgment("feasibility"),
)
