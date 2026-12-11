"""Private structural profile from the sufficient native originals."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    packet_sha256="daaece19ee6dad509a87cac09e9da33dae62ccbed7a81f439c8d6cdf70e436bd",
    sources=(
        "Filled left bay before the gate opens. Floor datum, depth and full interior dimensions.",
        "Right receiving bay from overhead showing usable floor, or bare right bay in the alternate.",
        "Closed bottom gate and registered vertical staff. Visible marks A–D in the receiving bay.",
    ),
    steps=(
        Step(
            "fill",
            "B1",
            ("v1",),
            "Register the volume initially held in the left pool.",
        ),
        Step(
            "reservoir",
            "J",
            ("v2", "v3"),
            "Combine the actually available receiving area with the receiving floor and the gate datum.",
        ),
        Step(
            "query",
            "Q",
            ("fill", "reservoir"),
            "Conserve initial water through the open bottom gate and test all four receiving wall points.",
        ),
    ),
    query_level=2,
    source_positions=(1, 3, 4),
    interfaces=("watertight partition bottom gate",),
    topology="Both pools are open to air. The pictured gate is initially shut. Its bottom opening is under the final level in both worlds and connects the single available right-hand fluid region. Neither pool overflows. All four marks are wall points.",
    judgment=FinalJudgment("feasibility"),
)
