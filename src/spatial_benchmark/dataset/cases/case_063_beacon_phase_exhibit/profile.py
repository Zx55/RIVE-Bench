"""Private evidence profile for a finite synchronized pointer alignment."""

from spatial_benchmark.dataset.authoring.difficulty import (
    AliasWitness,
    DifficultyProfile,
    FinalJudgment,
    Step,
    score_profile,
)

PROFILE = DifficultyProfile(
    sources=(
        "Crank arm at the START index, adjustable STOP block and the marked direction of travel.",
        "Starting A/B pointer pair angles, open belt trajectories and visibly equal input-to-dial pulley sizes.",
        "Starting C/D pointer pair angles, crossed belt trajectories and doubled input pulleys.",
        "The named red test drive after a short clockwise input jog, showing its colored moving stripe relative to the fixed white start.",
    ),
    steps=(
        Step(
            "stroke",
            "I",
            ("v1",),
            "Read the finite forward angular stroke between the two permanent physical stops.",
        ),
        Step(
            "red_witness",
            "I",
            ("v4",),
            "Order the input and red-pulse movement against their fixed starting directions.",
        ),
        Step(
            "shared_red_sign",
            "B2",
            ("stroke", "red_witness"),
            "Identify the covered red drive's response to the same clockwise crank under the equal-pulley premise.",
            AliasWitness(
                "A direction-preserving covered drive gives the same start views.",
                "Only C aligns, instead of only B.",
                "On the named red test disk the moving stripe is counterclockwise from its fixed white mark after the clockwise jog.",
            ),
        ),
        Step(
            "west_phases",
            "I",
            ("v2",),
            "Read both oriented start gaps and the signed 1:1 belt speed.",
        ),
        Step(
            "east_phases",
            "I",
            ("v3",),
            "Read both oriented start gaps and the negative doubled belt speed.",
        ),
        Step(
            "relative_phase",
            "J",
            ("shared_red_sign", "west_phases", "east_phases"),
            "Compose the red motion, independently driven ivory motion and observed phase for each pair to establish a directed circular closure.",
        ),
        Step(
            "same_instant",
            "Q",
            ("stroke", "relative_phase"),
            "Test whether the first common outward orientation falls strictly inside the same finite angular stroke.",
        ),
    ),
    judgment=FinalJudgment(
        kind="interior_events",
        shortcut="Compare the initial angular gaps or check the two end poses.",
        witness="Only B has its first shared outward bearing inside the permitted 90-degree crank stroke, at 55 degrees.",
    ),
    query_level=4,
    source_positions=(1, 2, 3, 4),
    packet_sha256="9119bcf26d5a2a8f5cc602958260f4884fd943886d8d32f7cf750cf3e1805a74",
    review_notes=(
        "The fifth photo has a visible standalone mechanical source and never sets the test-drive sign.",
        "A/B have equal unsigned initial gaps and opposite verdicts. D's closer-looking initial gap also misses.",
        "The exact positive-sign control gives zero relative rate and nonzero gaps in A and B. Open/crossed and rate magnitudes are visible.",
    ),
)

if __name__ == "__main__":
    print(score_profile(PROFILE))
    print(score_profile(PROFILE).total)
