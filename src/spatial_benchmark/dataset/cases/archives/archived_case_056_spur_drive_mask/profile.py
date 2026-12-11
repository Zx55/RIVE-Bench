"""Pre-evaluation structural difficulty and original evidence positions."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    packet_sha256="6d9716fa2ea6dd07370d9acd3018090f2879d2c3cad18d842b7f88830ba57881",
    sources=(
        "The indexed hand crank has an initial and desired stop on the input shaft.",
        "The first pair meshes across parallel shafts and the two compound wheels share a keyed shaft.",
        "The guard face is photographed from the far shaft end. Its key and index arrows locate three open slots.",
        "A stationary cover registers the four marked service ports to the same guard-face key.",
    ),
    steps=(
        Step("first_mesh", "I", ("v1", "v2"), "Apply the first signed tooth ratio."),
        Step(
            "second_mesh",
            "I",
            ("first_mesh",),
            "Transfer along the keyed axle and apply the second signed ratio.",
        ),
        Step(
            "guard_frame",
            "I",
            ("second_mesh", "v3"),
            "Reverse the signed index for the opposite shaft end.",
        ),
        Step(
            "hand",
            "I",
            ("guard_frame", "v3"),
            "Advance the initial guard aperture set.",
        ),
        Step(
            "window",
            "Q",
            ("hand", "v4"),
            "Look for apertures at the four fixed port positions.",
        ),
    ),
    judgment=FinalJudgment("local"),
    query_level=4,
    interfaces=("compound axle kinematic sign", "opposite face axis expression"),
    review_notes=(
        "Flipping the side the observer views controls signed indexing only. It does not reverse the actual gear spin, and copying the index sign from the handwheel gives a different port set.",
    ),
    source_positions=(1, 2, 3, 5),
)
