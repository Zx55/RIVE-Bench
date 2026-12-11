"""Six necessary photographs and independent volume and support branches."""

from spatial_benchmark.dataset.authoring.difficulty import (
    AliasWitness,
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "Outer plan, the full L outline and other covered footprint, peg scale and striped corner.",
        "Jade pocket depth from its moving scale against the rim and the outside thickness ruler.",
        "Amber blind pocket depth from its independent moving probe.",
        "Stand A and D ball-top centers in their striped placement outlines.",
        "Stand C and B ball-top centers in their striped placement outlines.",
        "Fitted striped rail and plumb line in one shared end-on survey.",
    ),
    steps=(
        Step(
            "pocket_registration",
            "B1",
            ("v1", "v2", "v3"),
            "Match the two physical rim-index and probe readings to their correctly oriented covered opening.",
        ),
        Step(
            "whole_prism",
            "I",
            ("v1", "v2"),
            "Recover the outside dimensions, gross volume and gross first moments from the body plan and fixed side ruler.",
        ),
        Step(
            "removed_prisms",
            "I",
            ("pocket_registration",),
            "Recover the two cut volumes and their signed first moments using their correct depths, with the backed-off notch retained.",
        ),
        Step(
            "remaining_moments",
            "J",
            ("whole_prism", "removed_prisms"),
            "Subtract the removed weight and moments from the independent gross geometry.",
        ),
        Step(
            "standing_chart",
            "B1",
            ("v1", "v4", "v5"),
            "Transfer the striped corner and body outline to the four different supported point triangles.",
        ),
        Step(
            "gravity_axis",
            "B2",
            ("v1", "v6"),
            "Read vertical relative to the mounted stand axis and its matching striped origin.",
            AliasWitness(
                "The same set of keyed stands can fit the opposite slope.",
                "Reversing the slope gives B and C.",
                "The fitted rail rises away from the striped key relative to the freely hanging line.",
                True,
            ),
        ),
        Step(
            "reaction_feasibility",
            "J",
            ("remaining_moments", "standing_chart", "gravity_axis"),
            "Project along the measured plumb and compare its support-plane point with all three directed support edges at each stand.",
        ),
        Step(
            "stand_query",
            "Q",
            ("reaction_feasibility",),
            "Select the contacts admitting three positive vertical reactions in the fitted mount.",
        ),
    ),
    judgment=FinalJudgment("feasibility"),
    query_level=3,
    interfaces=(
        "two covered pocket plans to their own depth rulers",
        "gravity projection to the four keyed stand charts",
        "same striped end on the block and fitted rail",
    ),
    packet_sha256="2635474eba8dd2a337fb9e5e6197d4effd12e1da1241ceec8da16e7f52a51a95",
    source_positions=(1, 2, 3, 4, 5, 6),
)
