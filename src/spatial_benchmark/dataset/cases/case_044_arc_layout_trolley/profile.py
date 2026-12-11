"""Provisional source graph for the arc-layout trolley."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    Step,
    score_profile,
)

PROFILE = DifficultyProfile(
    sources=(
        "Low view of the teal-bumper wheel, its two spindle ends, and crossed concrete joints.",
        "West plan crop of the A/B pairs, handle, green strip, and asymmetric deck spine.",
        "Low view of the rust-bumper wheel, its two spindle ends, and crossed concrete joints.",
        "East plan crop of the C/D pairs and the same asymmetric deck spine.",
    ),
    steps=(
        Step(
            "teal_axle",
            "B1",
            ("v1", "v2"),
            "Bind the near wheel footprint and line of its fixed spindle to the teal-end deck and floor.",
        ),
        Step(
            "rust_axle",
            "B1",
            ("v2", "v3", "v4"),
            "Map the rust-end wheel line into the same signed plan using the shared deck spine.",
        ),
        Step(
            "turn_center",
            "J",
            ("teal_axle", "rust_axle"),
            "Intersect both axle lines to obtain the instantaneous turn center.",
        ),
        Step(
            "turn_sense",
            "I",
            ("turn_center", "v2"),
            "Choose the rotation sense whose handle tangent approaches the green strip.",
        ),
        Step(
            "pair_tangents",
            "I",
            ("turn_center", "turn_sense", "v2", "v4"),
            "Recover the local direction of motion at each registered deck pin.",
        ),
        Step(
            "gap_sign",
            "Q",
            ("pair_tangents", "v2", "v4"),
            "Select the tangent directions with a positive component toward their paired disc centers.",
        ),
    ),
    query_level=1,
    source_positions=(1, 2, 3, 4),
    packet_sha256="b7c34038502af45894babd8f97339b636a411301adb6c20999d6cf7fb43283ac",
    review_notes=(
        "One scenery workshop and one local trolley station.",
        "The same signed distance-change predicate is applied at all pins.",
        "The two axle constraints jointly determine the hidden center.",
        "The RGB-measured guard bounds the common center before the four local tests.",
    ),
)


if __name__ == "__main__":
    score = score_profile(PROFILE)
    print(score)
    print(score.total)
