"""Reviewed six-source dependency graph."""

from spatial_benchmark.dataset.authoring.difficulty import (
    AliasWitness,
    DifficultyProfile,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "Starting south face and its copper sites, registered to the keyed bed.",
        "Starting west face and its copper sites, registered from the opposite side.",
        "Unmounted bed with direction, seated positions, and the physical linked seams of both channels.",
        "The in-service crossbar closes one starter outlet in the common signed frame.",
        "The retracted probe jig exposes the local top and asymmetric east plunger patterns.",
        "The signed keeper close-up identifies the fitted eccentric side of the east comb.",
    ),
    steps=(
        Step(
            "mounted_gate",
            "B2",
            ("v3", "v4"),
            "Resolve which real starter outlet is blocked.",
            AliasWitness(
                "The bare bed admits either route and both end on the same top face.",
                "Choosing the other mounted outlet gives AC instead of BD with the same fitted probe comb.",
                "The in-service screw seats and colored key triplet locate the actual blocked edge.",
            ),
        ),
        Step(
            "tipping_steps",
            "I",
            ("mounted_gate", "v3"),
            "Trace the unique path through the physically connected joints.",
        ),
        Step(
            "final_pose",
            "I",
            ("tipping_steps",),
            "Compose quarter turns about the successive edge axes.",
        ),
        Step(
            "signed_faces",
            "B1",
            ("v1", "v2", "v3", "v5"),
            "Align both starter face charts and the probe frame to common signed seat axes.",
        ),
        Step(
            "comb",
            "B2",
            ("v5", "v6"),
            "Identify the operating east plate orientation from its mounted keeper.",
            AliasWitness(
                "The same local jig pattern is compatible with either physical comb mounting.",
                "The unturned plate gives BC in the same die pose.",
                "The fitted local +Y keyed shoulder lies on the installed negative Y side.",
            ),
        ),
        Step(
            "probe_contacts",
            "I",
            ("final_pose", "signed_faces", "comb"),
            "Transfer each indexed probe site into the corresponding starter face.",
        ),
        Step(
            "brass_contact",
            "Q",
            ("probe_contacts",),
            "Test overlap with the observed brass discs on both face charts.",
        ),
    ),
    query_level=4,
    review_notes=(
        "Once the mounted gate is bound, tracing its linked edges is propagation.",
        "The turns are part of the pose calculation within one apparatus.",
    ),
    packet_sha256="b7207699f3cd983c965a127e258f68cde78fdb86db0943a79c38fdfcfb8ecb65",
    source_positions=(1, 2, 3, 5, 6, 7),
)
