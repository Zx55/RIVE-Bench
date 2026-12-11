"""Profile of the photographed evidence and required geometric judgments."""

from spatial_benchmark.dataset.authoring.difficulty import (
    AliasWitness,
    DifficultyProfile,
    Step,
)

PROFILE = DifficultyProfile(
    packet_sha256="06ceae5456c8bfd16c0ab0e033dc319e6c23c6d2e9efce712d0c9b38260910da",
    sources=(
        "The X inspection port shows bottom rise relative to the three-bolt origin.",
        "The matched Y port supplies independent transverse bottom rise.",
        "The physically connected overflow lip establishes the horizontal water surface.",
        "Overhead dry tank view gives four actual mat footprints before filling.",
    ),
    steps=(
        Step(
            "port",
            "B2",
            ("v1", "v2"),
            "Identify the lower sloped surface and match the two views by the common three-bolt tank corner.",
            AliasWitness(
                "Use the rectangular cleaning tank seen in the supplemental image as one of the two views.",
                "Its flat ribbed bottom eliminates the diagonal clipping boundary.",
                "The actual sloping tank has a three-bolt keyed corner visible in both orthogonal photos and at the attached lip.",
            ),
        ),
        Step(
            "plane",
            "I",
            ("port",),
            "Recover both signed grade components of the one planar floor.",
        ),
        Step(
            "lake",
            "J",
            ("plane", "v3"),
            "Intersect the sloped floor with the horizontal level at the live overflow lip.",
        ),
        Step(
            "patch",
            "J",
            ("lake", "v4"),
            "Check opposite corners of each mat on the recovered wet/dry boundary plane.",
        ),
        Step(
            "both",
            "Q",
            ("patch",),
            "Keep only mats with positive-area wet and dry parts.",
        ),
    ),
    query_level=4,
    interfaces=(
        "inspection ports to common tank corner",
        "tank floor to live overflow",
        "lip to dry mat elevations",
    ),
    source_positions=(1, 3, 4, 5),
)
