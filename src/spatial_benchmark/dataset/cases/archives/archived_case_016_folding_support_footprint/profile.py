"""Pre-evaluation structural difficulty and original evidence positions."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    packet_sha256="c89e6d2cd33ba950da9f23938c3ad11a8ce1994c93f4de26e4728a670b79a166",
    sources=(
        "The center spine shows two distinct hinge axes registered to the center beam.",
        "Two underside faces show the four actual attached feet before the wings fold to their stops.",
        "An indexed plan of the center assembly identifies the four pad centers.",
        "The low front view shows one tempting fifth point is a raised carry grip and cannot touch the floor.",
    ),
    steps=(
        Step(
            "fold",
            "I",
            ("v1", "v2"),
            "Independently transfer the four shoe positions across their respective registered hinge axes.",
        ),
        Step(
            "contact",
            "B0",
            ("fold", "v4"),
            "Reject the raised side grip and recover the convex footprint of contacts.",
        ),
        Step(
            "inside",
            "Q",
            ("contact", "v3"),
            "Classify the four pad centers by exact strict oriented edge tests.",
        ),
    ),
    judgment=FinalJudgment("local"),
    query_level=4,
    interfaces=("two hinge axes", "actual floor plane"),
    review_notes=(
        "Using an axis-aligned bounding rectangle or treating every visible underside feature as a contact support gives a different footprint.",
    ),
    source_positions=(1, 2, 4, 5),
)
