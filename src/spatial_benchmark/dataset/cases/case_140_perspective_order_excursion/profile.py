"""The reviewed source-only geometric inference and final judgment."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    packet_sha256="f8adf58f50a26a52dda7062ad1b99860a4bc8a393668898e604b7e5a6ca6955d",
    sources=(
        "The four physically distinct walk rails share one camera aim and have readable endpoints.",
        "Amber and blue mounts locate their projected crossing locus.",
        "The independently located green hanger fixes the farther crossing locus.",
    ),
    steps=(
        Step(
            "tracks",
            "B1",
            ("v1", "v2", "v3"),
            "Read signed camera and marker offsets from the common register.",
        ),
        Step(
            "crossings",
            "I",
            ("tracks",),
            "Find the distinct bearing-equality events from marker pairs at unequal depths.",
        ),
        Step(
            "verdict",
            "Q",
            ("crossings", "v1"),
            "Require amber to be between at both ends and outside somewhere within the walk.",
        ),
    ),
    query_level=4,
    interfaces=(),
    source_positions=(2, 3, 4),
    judgment=FinalJudgment(
        kind="interior_events",
        shortcut="requiring amber to be between the other markers only at the endpoints",
        witness=(
            "The two crossing loci are y=-2(8-x) against green and y=-(8-x) against blue. "
            "A, C, and D each traverse both crossings. B stays above both, so all four "
            "walks satisfy the endpoints-only shortcut. Shifting green gives the full "
            "excursion only on D, with B still satisfying the endpoints-only shortcut."
        ),
        query_steps=("crossings",),
    ),
)
