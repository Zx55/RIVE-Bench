"""Reviewed evidence dependencies of the fold-down model railway."""

from spatial_benchmark.dataset.authoring.difficulty import DifficultyProfile, Step


PROFILE = DifficultyProfile(
    sources=(
        "The low overview connects four named buildings to their fixed approaches on either side of the opening.",
        "The west upright leaf exposes its hinge and the two continuous rail paths, with matching 50 mm tip rulers and ochre and turquoise edge trims.",
        "The east upright leaf exposes the second hinge and signed end directions relative to the same ruler and trims.",
    ),
    steps=(
        Step(
            "binding",
            "B1",
            ("v1", "v2", "v3"),
            "Follow each named approach onto the hinged leaf and orient each path by the shared edge trims.",
        ),
        Step(
            "fold",
            "I",
            ("binding",),
            "Lower both leaves to the same plane. Map terminal offsets and tangents into the common crossing direction.",
        ),
        Step(
            "join",
            "Q",
            ("fold",),
            "Find the two named approaches whose centerlines are less than 12 millimeters apart laterally and turn by less than ten degrees at the middle join.",
        ),
    ),
    source_positions=(1, 2, 4),
    query_level=2,
    packet_sha256="c8cf3081cce42874f04f7782866604928db343695b98f5c19258f76868a44c50",
    review_notes=(
        "The loose single-track spare favors the shed and mill if substituted for an installed leaf.",
        "The shed and mill share the same lateral join position but turn by about 45 degrees.",
        "Both correct installed tips are angled in their pictures. The opposite hinges bring those slopes into one signed direction.",
    ),
)
