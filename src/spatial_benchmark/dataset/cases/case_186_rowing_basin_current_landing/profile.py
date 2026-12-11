from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "One overview with four landing bands, fixed brass piling and the whole route extent.",
        "Clipped piling, notched grout at observation ladder and drift marker without paddler.",
        "Same fixed piling offsets and the identifiable cork.",
        "The kayak with recognizable deck seam and datum direction aligned to the release line.",
        "Same protected lane and datum, with boat translation seen against visible marks.",
    ),
    steps=(
        Step(
            "drift",
            "B1",
            ("v1", "v2", "v3"),
            "Recover cork displacement relative to scored pilings.",
        ),
        Step(
            "pace", "B1", ("v4", "v5"), "Recover movement in calm-water heading frame."
        ),
        Step(
            "track",
            "J",
            ("drift", "pace"),
            "Add same-duration vectors in the quay frame.",
        ),
        Step("dock", "Q", ("track",), "Intersect the finite landing gate segments."),
    ),
    query_level=2,
    source_positions=(1, 2, 4, 5, 6),
    judgment=FinalJudgment(
        "feasibility",
        "Ignoring the current gives a landing near B (y = −1.0 m). The actual northward drift gives D. The reversed/control current sends the boat to A.",
        "default key D, alternate A",
    ),
    packet_sha256="24a3e5e263f467bb382c637892b56188d1a6a7a675b8ef2832fc2745929b39b8",
)
