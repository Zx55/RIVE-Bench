"""The six necessary originals and independent branches of the rail test."""

from spatial_benchmark.dataset.authoring.difficulty import DifficultyProfile, Step

PROFILE = DifficultyProfile(
    sources=(
        "Left rail tip and fixed bench zero with metric ticks.",
        "Right rail tip and the same bench zero in the second crop.",
        "Both mouths and square inner nose of A beside its two-metre rod.",
        "The narrow matched mouth widths and square inner boundary of B.",
        "Mouth widths matching B and the longer cut-back in C.",
        "D's narrowest opening and the largest diagonal corner cut.",
    ),
    steps=(
        Step(
            "register_ends",
            "B1",
            ("v1", "v2"),
            "Align the two end surveys using the same physical zero stripe and its row of fasteners.",
        ),
        Step(
            "axis_extent",
            "I",
            ("register_ends",),
            "Recover overall rigid axis length and halfwidth from the registered opposite endpoints.",
        ),
        Step(
            "lane_charts",
            "B1",
            ("v3", "v4", "v5", "v6"),
            "Bind physical two-metre standards to the corresponding entire lane and read both mouth widths and each complete inner boundary.",
        ),
        Step(
            "swept_capacity",
            "I",
            ("lane_charts",),
            "Determine each lane's all-angle angular bottleneck and finite end staging capacity, including the opposite direction obstruction.",
        ),
        Step(
            "finite_clearance_verdict",
            "Q",
            ("axis_extent", "swept_capacity"),
            "Compare the measured rail envelope with each lane's continuous capacity to select the lanes admitting a positive-clearance motion between both terminal poses.",
        ),
    ),
    query_level=3,
    interfaces=(
        "split end photographs to the bench witness",
        "survey standards to the four complete installed guide profiles",
    ),
    topology="Two straight arms and one right-angle corner per candidate, with no alternate exit or lifting route.",
    review_notes=(
        "Plain B and clipped C have equal arm mouth widths. A width-only or single-diagonal decision changes the answer.",
        "D has the narrowest straight mouth, and its 1.60 m cut increases usable turning clearance.",
    ),
    packet_sha256="3f1b2a4edd93d926e60e23d3673d5972838a068764f42bef20cc7b9b934fad27",
    source_positions=(1, 2, 3, 4, 5, 6),
)
