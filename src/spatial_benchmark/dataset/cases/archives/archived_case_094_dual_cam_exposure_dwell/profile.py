"""Private source graph and observation roles."""

from spatial_benchmark.dataset.authoring.difficulty import (
    AliasWitness,
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "The bench gauge gives the advance per input tick for the fork and square cassettes.",
        "The first cam's edge and window length give its clear travel interval for each station.",
        "The second cam's edge and window length give its clear travel interval for each station.",
        "The timer shows the required dwell and the shared cutoff.",
        "The fitted shafts run from the square cassette to the first cam and from the fork cassette to the second.",
    ),
    steps=(
        Step(
            "fitted_rates",
            "B2",
            ("v1", "v5"),
            "Match the bench locator profiles to the cassettes fitted on the two working shafts.",
            alias=AliasWitness(
                alternative="Assign the left bench cassette to the first cam and the right bench cassette to the second.",
                effect="The resulting rates (2, 3) give D. The fitted rates (3, 2) give CD.",
                decisive_cue="The fitted linkage shows the one-peg square on the first cam shaft and the two-peg fork on the second.",
                nonlocal_resolution=True,
            ),
        ),
        Step(
            "verdict",
            "Q",
            ("fitted_rates", "v2", "v3", "v4"),
            "Use one clock to find each station's continuous clear dwell before cutoff and apply the strict duration threshold.",
        ),
    ),
    query_level=4,
    interfaces=("First blocking cam", "Second blocking cam"),
    packet_sha256="7653c947fc10ade18d4203a3a1b3f2716f4c14ff7bd678ed98fb4ab3a39e4346",
    source_positions=(1, 3, 4, 5, 6),
    judgment=FinalJudgment(
        kind="interior_events",
        shortcut="first cam only",
        witness="Testing only the first cam gives BCD. Testing both cams with the fitted rates gives CD.",
    ),
)
