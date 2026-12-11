"""Evidence profile for the frozen park staging bay originals."""

from spatial_benchmark.dataset.authoring.difficulty import (
    AliasWitness,
    DifficultyProfile,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "Outside striped threshold and the keyed drain crossing along the inlay.",
        "Replacement slabs and the inlay's next matched section.",
        "Repeating stud triplets and the handed repair-joint cues next to the crossings.",
        "Service cover with yellow insets and the terminal survey socket.",
        "Square planter, round stone, and connected bronze inlay around the next bend.",
        "Checkered outside entrance and drain crossings to the lettered staging bays.",
        "Lettered portal plaques, beam lower edges, and yellow clearance tabs.",
    ),
    steps=(
        Step(
            "repeat_crossing",
            "B2",
            ("v1", "v3"),
            "Identify the one repeated crossing before counting side changes.",
            alias=AliasWitness(
                alternative="Treat the crossing at the second identical stud triplet as a separate eighth encounter.",
                effect="The even count puts the survey socket outside and qualifies only Red.",
                decisive_cue="The matching repair joint has its shorter leg turning toward the studs.",
            ),
        ),
        Step(
            "plaza",
            "B0",
            ("repeat_crossing", "v3", "v5"),
            "Continue the inlay through the square planter and round stone overlap.",
        ),
        Step(
            "slabs",
            "B0",
            ("plaza", "v5", "v2"),
            "Match the replacement slabs in the next overlap.",
        ),
        Step(
            "socket",
            "B0",
            ("slabs", "v2", "v4"),
            "Match the service cover to complete the path to the socket.",
        ),
        Step(
            "socket_side",
            "I",
            ("socket",),
            "Propagate the known outside state through the seven proper crossings.",
        ),
        Step(
            "portal_frame",
            "B0",
            ("v6", "v7"),
            "Bind each bay's identified location to its lettered clearance portal.",
        ),
        Step(
            "qualifying_bays",
            "Q",
            ("socket_side", "portal_frame", "v6", "v7"),
            "Compare each bay's side and require its lower beam edge to clear the frame tabs.",
        ),
    ),
    query_level=2,
    interfaces=("Common drain boundary between the inside and outside court regions",),
    review_notes=(
        "Repeated crossings of the same boundary contribute to parity, while layout counts one boundary.",
    ),
    packet_sha256="39ba963cba2b8f86748cf9f7ccc2557f0116c97a1f7058cc0d3925d7c36fb1f1",
)
