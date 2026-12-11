"""Source graph for the reflected pilot and separate physical legs."""

from spatial_benchmark.dataset.authoring.difficulty import (
    AliasWitness,
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    packet_sha256="544e664b35b896eb0cf53e579e9cd913f423243729ab6fd62b90c9cbf079b46a",
    sources=(
        "The upper survey registers the test eye and emitter in the shared XY frame.",
        "The actual reflected pilot position fixes its measured approach slope.",
        "The lower frame has four registered eye and tag pairs.",
        "The entry shutter survey shows its finite opening at X=4.",
        "The exit shutter survey shows its independent finite opening at Y=10.",
        "The mirror travel guide gives the 45-degree orientation and the actual pane span.",
    ),
    steps=(
        Step(
            "reflector",
            "B2",
            ("v1", "v2", "v6"),
            "Invert the physically observed pilot to recover the hidden plane offset.",
            AliasWitness(
                "Fit another mirror offset consistent with the unobserved pilot.",
                "The changed pilot spot moves the key from AC to BC.",
                "The reflected point on the upper card selects the actual affine mirror plane.",
                nonlocal_resolution=True,
            ),
        ),
        Step(
            "pairs",
            "J",
            ("reflector", "v3"),
            "Unfold each tag across that recovered plane.",
        ),
        Step(
            "apertures",
            "J",
            ("pairs", "v4", "v5", "v6"),
            "Check the actual finite pane and trace both physical legs to their independent shutters.",
        ),
        Step(
            "result", "Q", ("apertures",), "Keep pairs satisfying both actual openings."
        ),
    ),
    query_level=4,
    source_positions=(1, 2, 3, 5, 6, 7),
    judgment=FinalJudgment(
        "feasibility",
        shortcut="Trace only one leg of the folded optical path.",
        witness="Entry alone gives ABC, exit alone gives ACD, and both give AC.",
    ),
    interfaces=(
        "upper reflected pilot",
        "registered lower eye and tag banks",
        "independent orthogonal shutters",
    ),
)
