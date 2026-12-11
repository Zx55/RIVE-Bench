"""Measured magnification, transferred shadow center and complete footprint checks."""

from spatial_benchmark.dataset.authoring.difficulty import (
    AliasWitness,
    DifficultyProfile,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "The installed circular stencil, two equal-height sockets and three guide posts.",
        "The cast shadow's current diameter, horizontal center and two guide feet.",
        "The full outlines of the four square samples and the shared cream guide.",
    ),
    source_positions=(1, 2, 3),
    packet_sha256="f4b3c2868aad82248997e4fe14be193efa1cec0d8a3f49cb7b4192cc244b9c40",
    steps=(
        Step(
            "disc",
            "B2",
            ("v1", "v2"),
            "Use the bar and guides to distinguish the actual stencil from a smaller nearby disc.",
            AliasWitness(
                "A smaller similar stencil is visible in a different bay.",
                "It gives a larger enlargement and moves the new shadow toward the rust square.",
                "The paired sockets and shared guide posts identify the installed stencil.",
            ),
        ),
        Step(
            "magnification",
            "I",
            ("disc", "v2"),
            "Compare the old shadow diameter with the installed stencil diameter.",
        ),
        Step(
            "shadow_shift",
            "I",
            ("magnification", "v1", "v2"),
            "Move the projected center opposite the light's known lateral displacement.",
        ),
        Step(
            "footprints",
            "Q",
            ("shadow_shift", "v2", "v3"),
            "Check each square's farthest corner against the new circle.",
        ),
    ),
    query_level=2,
    interfaces=("upper bar survey to floor shadow", "floor shadow to sample area"),
    review_notes=(
        "The old shadow is a native cast shadow from the actual point emitter.",
        "The resource-independent evidence retains full edge margins after emitter, thickness, and measurement allowances.",
    ),
)
