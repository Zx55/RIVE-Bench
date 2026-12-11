from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "One level basin floor and clearly separated four inlet lips. Match colors and clips to the reverse angle.",
        "Actual gasket disk, four fixed tubes and their receiving tray labels.",
    ),
    steps=(
        Step(
            "inlet",
            "B1",
            ("v1", "v2"),
            "Identify open inlets and trace their separate tubes.",
        ),
        Step(
            "first",
            "Q",
            ("inlet",),
            "Find the lowest open lip above the common basin floor.",
        ),
    ),
    query_level=1,
    source_positions=(1, 3),
    judgment=FinalJudgment(
        "local",
        "Underlying common geometry puts A lower than all others. It is capped in the public world, so using height alone gives A while the checked key is C.",
        "default key C, alternate A",
    ),
    packet_sha256="83cdb2802c746a83c7de0623eed7d7a541b819bf6db6f75aeb13a80259acea19",
)
