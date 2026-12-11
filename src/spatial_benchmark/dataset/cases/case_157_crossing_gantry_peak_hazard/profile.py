"""Private source graph and observation roles."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "The seated lift cam's triangular side profile fixes the load top heights; the independent blade height fixes contact.",
        "The same drive clock ties the lift rise and fall to the two occupancy windows.",
        "First-carrier finite bounds determine where the load can be under the blade.",
        "Blade occupancy must be simultaneous with load occupancy; a projection crossing does not by itself imply contact.",
    ),
    steps=(
        Step(
            "registered",
            "I",
            ("v1",),
            "Recover the three fitted lift profile knots and the blade underside in the same physical height datum.",
        ),
        Step(
            "envelope",
            "I",
            ("registered", "v2"),
            "Recover the piecewise lift envelope in the common drive clock. This separate timing registration determines the slopes and interior peak instant.",
        ),
        Step(
            "overlap",
            "J",
            ("v3", "v4"),
            "Intersect the two moving bodies' crossing occupancy windows to localize possible contact.",
        ),
        Step(
            "active_segments",
            "J",
            ("overlap", "envelope"),
            "Restrict the timed lift trajectory to the shared crossing interval, identifying which lift segments are actually relevant to contact.",
        ),
        Step(
            "verdict",
            "Q",
            ("active_segments",),
            "Evaluate the lift over the full feasible interval, including an interior peak even when both ends are clear.",
        ),
    ),
    query_level=4,
    interfaces=(
        "Gantry lift profile and fitted blade",
        "Shared drive timing at turnaround",
        "Loaded gantry approach rails",
    ),
    packet_sha256="c9b96b426dcd88ad6bfe2ff802b5f32ea4f7ef4ab2a022d4aa884e41d09f6099",
    source_positions=(1, 3, 4, 5),
    judgment=FinalJudgment(
        kind="swept_envelope",
        shortcut="intersection endpoints only",
        witness="intersection endpoints only yields BCD; full evaluation yields BC.",
        query_steps=(),
    ),
)
