"""Profile the two clock registrations and the finite combined event test."""

from spatial_benchmark.dataset.authoring.difficulty import (
    AliasWitness,
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "The fitted drive makes two striker and three lockout pitches per common tick and stops at the terminal catch.",
        "Read three separate initial indices per option including the rear collar's own uninstalled zero.",
        "Each tray has two physical contacts along the calibrated drive scale.",
        "The fitted rear spline fixes the signed shift relative to the drive zero.",
    ),
    steps=(
        Step(
            "spline_seat",
            "B2",
            ("v4",),
            "Identify the fitted seat and its signed phase on the rear shaft.",
            AliasWitness(
                "The same collar fits four pitches back on a second physical spline.",
                "The public A and D fail and B has exactly two usable strikes.",
                "The rear key and drive-home mark resolve the alternate registration.",
                True,
            ),
        ),
        Step(
            "rear_indices",
            "J",
            ("v2", "spline_seat"),
            "Recover the actual installed rear indexes from the fitted seat and separately measured loose index marks.",
        ),
        Step(
            "finite_count",
            "Q",
            ("v1", "v2", "rear_indices", "v3"),
            "Generate every striker crossing before the physical stop, check both circular lockout distances and window endpoints, then count.",
        ),
    ),
    source_positions=(1, 2, 4, 5),
    review_notes=(
        "Reclock only the fitted spline to change AD to B. With the fitted spline fixed, change only B's loose rear index from 10 to 6 to change AD to ABD.",
    ),
    query_level=3,
    interfaces=("front lockout", "rear lockout", "tray collection", "terminal catch"),
    judgment=FinalJudgment(
        "interior_events",
        "Checking only the front wheel returns A. Ignoring the physical stop also returns A.",
        "base A D, offset control B",
    ),
    packet_sha256="4e04bb18a3d555ef5a3d932773502fafa824e7a51575775d6f811d7aac688c14",
)
