"""Evidence profile for the frozen exhibition wing originals."""

from spatial_benchmark.dataset.authoring.difficulty import (
    AliasWitness,
    DifficultyProfile,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "Left exposed shelf shoulder without the globe, the stud row, and the blue datum.",
        "Right exposed shoulder without the globe and the same stud row.",
        "Charcoal and green mosaics with the common-direction arrow marks.",
        "Rotated middle chart with green and two similar ochre ring mosaics.",
        "Ochre ring with its ivory corner and blue mosaic on the shelf datum.",
        "First pair of lettered mats, charcoal seam, and their facing arrows.",
        "Second pair of mats, the same seam, and their opposite facings.",
    ),
    steps=(
        Step(
            "left_limit",
            "I",
            ("v1",),
            "Recover a lower bound on the hidden globe from the empty exposed shelf.",
        ),
        Step(
            "right_limit",
            "I",
            ("v2",),
            "Recover an upper bound from the oppositely exposed shelf.",
        ),
        Step(
            "shelf_interval",
            "J",
            ("left_limit", "right_limit"),
            "Intersect the two exclusions in the stud coordinates.",
        ),
        Step(
            "middle_orientation",
            "B1",
            ("v3", "v4"),
            "Align the turned middle chart using the grout arrows.",
        ),
        Step(
            "ochre_registration",
            "B2",
            ("middle_orientation", "v4", "v5"),
            "Select the ring shared with the blue-datum approach.",
            alias=AliasWitness(
                alternative="Use the similar ring with its ivory corner opposite in the common chart.",
                effect="Shift the admitted lamp interval three tiles and select A and B instead of A and D.",
                decisive_cue="Compare the ivory corner after aligning all pale arrows to the common direction.",
            ),
        ),
        Step(
            "foyer_interval",
            "I",
            ("ochre_registration", "shelf_interval", "v3", "v5"),
            "Sum the three observed signed offsets to transport the interval into the foyer.",
        ),
        Step(
            "mat_frame",
            "B1",
            ("v3", "v6", "v7"),
            "Register the common charcoal line and each mat's signed heading.",
        ),
        Step(
            "left_of_mats",
            "Q",
            ("foyer_interval", "mat_frame"),
            "Test that the entire lamp interval is on the left in each mat's facing frame.",
        ),
    ),
    query_level=1,
    interfaces=(
        "Foyer charcoal seam to reading passage",
        "Reading passage to ochre book-wing crossing",
        "Ochre crossing to the blue shelf approach",
    ),
    packet_sha256="5e57620fbd2408f91f8278d5dbc6b14573ace6f6cd754b4a481a82828360319d",
)
