"""Structural profile of mill guard sweep."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    packet_sha256="29411fbdc33b625391e23d8d2361c36dd9f5a63f85a18f2a341889a5900b6259",
    sources=(
        "The top photograph gives the pivot, the signed stops, the two handle endpoints, and the knob centers in the same frame.",
        "The side photograph compares handle and knob heights against the same upright.",
    ),
    steps=(
        Step(
            "swing",
            "I",
            ("v1",),
            "Recover the short signed swing and finite radial bounds around the pivot.",
        ),
        Step(
            "knob",
            "B1",
            ("v1", "v2"),
            "Associate each plan position with its height on the same knob carrier.",
        ),
        Step(
            "reach",
            "J",
            ("swing", "knob"),
            "Test both annular-sector occupancy and whether the knob lies in the handle plane.",
        ),
        Step(
            "answer",
            "Q",
            ("reach",),
            "Select the knobs touched in individually tested swings.",
        ),
    ),
    judgment=FinalJudgment(
        kind="swept_envelope",
        shortcut="Check the two stop poses or ignore the handle height.",
        witness="A, C and D lie inside the signed annular sector at the handle height, whereas B is higher.",
    ),
    query_level=4,
    interfaces=("guard mounting", "fence plan", "fence elevation"),
    topology="Only knobs within the signed annular sector and handle height can be touched. B is at the wrong height. A, C and D are in the sweep with positive clearance from both stops.",
    source_positions=(1, 2),
)
