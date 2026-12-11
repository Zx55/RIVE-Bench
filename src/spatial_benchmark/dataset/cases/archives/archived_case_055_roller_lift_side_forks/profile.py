"""Pre-evaluation structural difficulty and original evidence positions."""

from spatial_benchmark.dataset.authoring.difficulty import DifficultyProfile, Step

PROFILE = DifficultyProfile(
    packet_sha256="f6ccad9be5ae8747a77d83531b9623934f439bc327feae069c6737f32f693652",
    sources=(
        "The suspended crosshead is visibly supported by two rope segments; the free tail moves between the marked stops.",
        "The opposed cam and its paired index scales specify the second lip's opposite half movement.",
        "Four fork collars carry two prongs each; their tips share the same base scale as the two lifted lips.",
    ),
    steps=(
        Step(
            "travel",
            "I",
            ("v1",),
            "Free rope travel divided across its two live spans gives the lift.",
        ),
        Step(
            "link",
            "I",
            ("travel", "v2"),
            "Propagate the inverted companion displacement and recover both final underside heights.",
        ),
        Step(
            "clear",
            "Q",
            ("link", "v3"),
            "Compare both same-side prong tips with both final undersides under the strict gap rule.",
        ),
    ),
    query_level=4,
    interfaces=("rope around moving pulley", "opposed cam collar"),
    review_notes=(
        "Comparing just the pulley-supported orange lip accepts B incorrectly. A cam ratio alone gives no movement until the live-span geometry has been recovered.",
    ),
    source_positions=(1, 3, 4),
)
