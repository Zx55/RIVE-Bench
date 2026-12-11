from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "Full rectangular footprints, common floor reference, distinguished surfaces and inlet clamps.",
        "Three initial vertical fill levels, gauge bands, plumb-aligned pitch and lower floor datum.",
        "Actual joined port for both ends of the fitted hose, using keyed ferrules visible in the overview.",
    ),
    steps=(
        Step(
            "pair",
            "B1",
            ("v1", "v3"),
            "Bind the connected low tank via keyed ferrules.",
        ),
        Step(
            "volume",
            "J",
            ("pair", "v2"),
            "Use measured area and height in each connected tank.",
        ),
        Step(
            "band",
            "Q",
            ("volume",),
            "Conserve liquid volume and classify the final common height.",
        ),
    ),
    query_level=2,
    source_positions=(1, 2, 4),
    judgment=FinalJudgment(
        "feasibility",
        "Unweighted level averaging gives 0.75 m in the public world and misses all bands. Connecting the wide tank instead of the actual narrow one gives B rather than C.",
        "default key C, alternate B",
    ),
    packet_sha256="4315af8b9677639b5a7572e1f7af3dfe15d5f6043d6244df4abf16b44190d850",
)
