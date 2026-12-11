"""Two signed tube projections precede a full three-axis swept-body test."""

from spatial_benchmark.dataset.authoring.difficulty import (
    AliasWitness,
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "The front weld survey shows the lateral positions and parallel levels of the collars.",
        "The crosswise survey reveals the hidden middle leg and its matching collar sequence.",
        "The brass-square keyed jig plan supplies the four candidate frame footprints.",
        "The height chart shows the two travel stops and four checking-head elevations.",
        "The keyed X–height guide shows a signed transverse traverse at an intermediate depth.",
    ),
    steps=(
        Step(
            "collars",
            "B2",
            ("v1", "v2"),
            "Match the repeated colored collar sequence in both views.",
            AliasWitness(
                "Place the long final leg along the reflected depth direction.",
                "The aligned D frame would no longer intersect it.",
                "The fixed mint Y+ arm registers signed depth to the matching arm on the jig plan.",
            ),
        ),
        Step(
            "shape",
            "I",
            ("collars",),
            "Reconstruct the full three-dimensional orthogonal tube centerline.",
        ),
        Step(
            "seating",
            "B1",
            ("shape", "v3"),
            "Seat the pipe profile over the brass-square flange in the marked jig frame.",
        ),
        Step(
            "installed_path",
            "I",
            ("seating", "v4", "v5"),
            "Register the fitted guide to X+ and the common stops. Recover the three orthogonal stages.",
        ),
        Step(
            "sweep",
            "J",
            ("installed_path", "shape"),
            "Construct exact swept volumes of the fixed-attitude tube members over each guide stage.",
        ),
        Step(
            "query",
            "Q",
            ("sweep", "v3", "v4"),
            "Test each whole candidate head against the union of the three phase sweeps.",
        ),
    ),
    judgment=FinalJudgment(
        kind="swept_envelope",
        shortcut="Join the endpoints of the three-stage path into a single swept box for each part.",
        witness="The joined box falsely hits A and gives ACD. Only C and D contact the actual piecewise sweep.",
    ),
    query_level=4,
    interfaces=(
        "Bench flange to receiving jig",
        "Keyed carriage to the fitted traverse",
    ),
    packet_sha256="07ca64dca7b0dd9795b886e7ed9eff864d25c0879e885f78d2b4f6eef47feab2",
    source_positions=(1, 2, 3, 4, 5),
)
