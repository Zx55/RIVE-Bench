from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "Urn axis, entire tray with a lopsided end, four studs; the handle does not move the center.",
        "Complete four-foot footprints and a common reference outline. Bases should look like powder-coated stands.",
    ),
    steps=(
        Step(
            "load",
            "B1",
            ("v1", "v2"),
            "Register the actual urn axis to the base corner stud.",
        ),
        Step("supported", "Q", ("load",), "Test support polygon containment."),
    ),
    query_level=1,
    source_positions=(1, 3),
    judgment=FinalJudgment(
        "local",
        "Choosing the base centered on the tabletop instead of on the urn gives C in the public world. Moving the urn to the feasible C area changes the actual key to C.",
        "default key B, alternate C",
    ),
    packet_sha256="be69ab155c3a227381c1fc08f0f166d1d71fb100bc23295e35fcb5a24c631394",
)
