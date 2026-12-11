"""Structural profile of archive case turn bays."""

from spatial_benchmark.dataset.authoring.difficulty import DifficultyProfile, Step

PROFILE = DifficultyProfile(
    packet_sha256="83aa1ef385e4b50ef88a2c1db8e746b57b5d437ee8d2f135bc7cb81c1a1085d4",
    sources=(
        "The glass case starts lengthwise between the two arrows. Its narrow end fits a throat and its long side needs a wide opening.",
        "The near warehouse plan places the wide branch and the level route into the southern room. The striped entrance mat and two blue insets set the frame.",
        "The far plan identifies the two narrow upper throats and the narrow passage into room D. It overlaps the near survey at the blue insets.",
        "The floor detail separates the two round turntables from the square access hatch at the room D fork.",
        "A low oblique view shows the exposed stair nosings between the round turntable and the B landing.",
    ),
    steps=(
        Step(
            "orient",
            "I",
            ("v1",),
            "Recover the loaded axis and compare the long and short sides against the narrow and wide throats.",
        ),
        Step(
            "align",
            "B1",
            ("v2", "v3"),
            "Register the near and far floors by their offsets around the paired blue insets.",
        ),
        Step(
            "turn",
            "B1",
            ("align", "v4"),
            "Transfer the passages into the turntable and hatch view.",
        ),
        Step(
            "closed",
            "J",
            ("orient", "turn", "v5"),
            "Propagate both cargo orientations from the striped mat, respecting wide joins, narrow necks and the step.",
        ),
        Step(
            "answer",
            "Q",
            ("closed",),
            "Report which rooms the resulting finite pose graph can enter.",
        ),
    ),
    query_level=4,
    interfaces=("threshold", "near corridor", "wide crossing", "far bays"),
    topology="A is reached by a side translation through the level wide opening. For C, rotate at both working turntables and respect the narrow throats. The raised landing blocks B after a valid turn, and the fixed square hatch leaves D inaccessible.",
    source_positions=(2, 3, 4, 5, 6),
)
