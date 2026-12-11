"""Private shortest reviewed solution for the laundry door."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "The washer and the cream door with reeded upper glass are inside the same room.",
        "The reeded and solid leaves, their opening direction, and the three furniture positions.",
    ),
    source_positions=(1, 3),
    packet_sha256="631722c542c447ec728fbca99474009cc325bdc35af9aa12a898079e5ec89374",
    steps=(
        Step(
            "leaf_identity",
            "B0",
            ("v1", "v2"),
            "Identify the laundry-room leaf by its visible reeded upper panel.",
        ),
        Step(
            "contact",
            "Q",
            ("leaf_identity", "v2"),
            "Compare each hall object's footprint with the laundry leaf's outward sweep.",
        ),
    ),
    judgment=FinalJudgment(
        kind="swept_envelope",
        shortcut="Inspect only the initial open-leaf pose and final right-angle pose.",
        witness="The stool lies in the covered sector between the door bearings.",
    ),
    query_level=4,
    interfaces=("laundry-to-hall doorway",),
    review_notes=(
        "The lower crop shows an adjacent solid leaf without its distinguishing upper panel.",
        "The hamper is a genuine collision for that adjacent leaf.",
    ),
)
