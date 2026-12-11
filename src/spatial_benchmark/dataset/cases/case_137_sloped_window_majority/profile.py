"""The reviewed source-only geometric inference and final judgment."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    packet_sha256="f43e28937b264243efb76cf56e12a8c416a47f3bbcc65f3bcf3b5030e0f8892b",
    sources=(
        "The lateral approach survey gives Y at the two numbered eye stops.",
        "The height survey supplies the same eyes' start and stop Z at each matched approach.",
        "The opaque near face gives its four exact aperture limits in the common height and lateral frame.",
        "The far face gives a separately active lateral limit and the real white tag's depth.",
    ),
    steps=(
        Step(
            "walks",
            "B1",
            ("v1", "v2"),
            "Combine registered lateral and vertical coordinate observations at the same signed eye endpoints.",
        ),
        Step(
            "rays",
            "J",
            ("walks", "v4"),
            "Project each affine eye path toward the registered white tag.",
        ),
        Step(
            "near",
            "I",
            ("rays", "v3"),
            "Clip projected motion to the near portal's finite rectangle.",
        ),
        Step(
            "far",
            "I",
            ("rays", "v4"),
            "Clip projected motion to the separately measured far portal.",
        ),
        Step(
            "verdict",
            "Q",
            ("near", "far"),
            "Test whether the combined visible phase occupies more than half of the walk.",
        ),
    ),
    query_level=4,
    interfaces=("near portal", "far portal"),
    source_positions=(1, 2, 3, 5),
    judgment=FinalJudgment(
        kind="interior_events",
        shortcut="Dropping either portal when clipping the eye path.",
        witness="The near-only key is ACD and the far-only key is BCD. The simultaneous allowed region has lateral bounds (-2.5,-1) and height bounds (1.5,4.5) at the walker plane. Exact affine clipping yields fractions 3/10, 0, 2/3, and 1 and key CD. The lowered near ceiling clips D below the threshold and yields C.",
    ),
)
