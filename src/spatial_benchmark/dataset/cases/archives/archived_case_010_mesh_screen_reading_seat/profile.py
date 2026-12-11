"""Structural profile of mesh screen reading seat."""

from spatial_benchmark.dataset.authoring.difficulty import DifficultyProfile, Step

PROFILE = DifficultyProfile(
    packet_sha256="c675ca17ddd50311488e7a373d6ffa6cc3c6abb9b338c5c0da8ee79bcc97c28f",
    sources=(
        "The overhead photo shows the depth of each separate screen and the red label. All eye marks lie at the same near depth.",
        "The stool front gives the horizontal position and vertical eye mark for each stool.",
        "The first screen front gives the near rectangular aperture in the aligned rails.",
        "The second screen front gives the far rectangular aperture.",
        "The separate label front gives all four labeled face edges in the aligned rails.",
    ),
    steps=(
        Step(
            "align",
            "B1",
            ("v1", "v2"),
            "Place the candidate eye heights in the screen and label depth frame.",
        ),
        Step(
            "frame",
            "J",
            ("v3", "v4", "v5"),
            "Recover the two aperture bounds and the label rectangle.",
        ),
        Step(
            "projection",
            "J",
            ("align", "frame"),
            "Interpolate all label corners to the plane of each aperture.",
        ),
        Step(
            "answer",
            "Q",
            ("projection",),
            "Test each seat for entire-label visibility through both frames.",
        ),
    ),
    query_level=2,
    interfaces=("row of seats", "near opening", "far opening"),
    topology="A misses at the near left jamb. B sees the center but loses the far upper edge. C clips the far right corner. D fits the whole label in both openings.",
    source_positions=(1, 2, 3, 4, 6),
)
