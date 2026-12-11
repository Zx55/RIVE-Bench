"""Profile of the photographed evidence and required geometric judgments."""

from spatial_benchmark.dataset.authoring.difficulty import (
    AliasWitness,
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    packet_sha256="15ebfe75dc3aeacba3adef099b6cd05a813a639c738a5842f3c88edeb4122e56",
    sources=(
        "Top crop shows scanner mount to aperture in the shared gallery grid.",
        "Side crop fixes rise with sign, and fixed brass calibration wedge sets cone angle.",
        "Near-overhead view of four floor attachment locations.",
        "Levels of the four uniquely indexed reflectors above their mounts.",
        "The opaque screen section gives its finite width and installed height range.",
        "The top view fixes the plane and which of two clamp seats is actually fitted.",
    ),
    steps=(
        Step(
            "live",
            "B2",
            ("v1", "v2"),
            "Identify the same rectangular mounting head and forward aperture in both projections.",
            AliasWitness(
                "Use the backward-sloped axis of the replacement head on the trolley.",
                "The alternate side rise produces only A.",
                "The rectangular paired frame appears in the scanner's top and side crops; the trolley photo shows a divided round seat.",
            ),
        ),
        Step(
            "axis",
            "I",
            ("live",),
            "Recover the scanner's signed forward vector and the actual cone aperture.",
        ),
        Step(
            "points",
            "B1",
            ("v3", "v4"),
            "Match physically lettered mounting receivers across plan and level views.",
        ),
        Step(
            "angles",
            "J",
            ("axis", "points"),
            "Use the reconstructed three-dimensional directions rather than either alone.",
        ),
        Step(
            "inside",
            "I",
            ("angles",),
            "Test the signed angular cone at the four reflector centres.",
        ),
        Step(
            "shield",
            "B2",
            ("v5", "v6"),
            "Register the finite shield rectangle using the installed lock position.",
            AliasWitness(
                "The otherwise identical near lock holds the same screen.",
                "The alternate lock obstructs another in-cone reflector.",
                "The installed lock pin locates the actual offset.",
            ),
        ),
        Step(
            "verdict",
            "Q",
            ("inside", "shield", "points"),
            "Intersect each forward segment with the finite installed screen and retain the unobstructed directions.",
        ),
    ),
    query_level=4,
    interfaces=(
        "scanner plan to signed side crop",
        "gallery floor to reflector height",
        "two seat lock rail and screen section",
    ),
    source_positions=(2, 3, 4, 5, 6, 7),
    judgment=FinalJudgment(kind="feasibility"),
)
