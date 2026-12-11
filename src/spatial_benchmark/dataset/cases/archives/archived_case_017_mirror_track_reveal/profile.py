"""Profile of reflected visibility through a finite mirror and foreground gap."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    packet_sha256="d0f8c6697df87c36b1d415c4cb0a940c8e81bc72d1a267c0936f7e29865e794c",
    sources=(
        "Four pairs of transfer marks put the walking endpoints on a common rail.",
        "The silver face, edges and green target recover the virtual reflected point.",
        "The installed foreground sleeve fixes the two endpoints of a blocked band.",
    ),
    steps=(
        Step(
            "frame",
            "B1",
            ("v1", "v2", "v3"),
            "Register the floor maps and locate the reflecting face.",
        ),
        Step(
            "virtual",
            "I",
            ("frame", "v2"),
            "Reflect the real green tag across the finite mirror plane.",
        ),
        Step(
            "ray",
            "I",
            ("virtual",),
            "Use the virtual point to determine the incidence ray from a rail position.",
        ),
        Step(
            "joint",
            "J",
            ("ray", "v3"),
            "Bind mirror extent and foreground obstruction in the same span of moving eye positions.",
        ),
        Step(
            "query",
            "Q",
            ("joint", "v1"),
            "Test each complete walk against one continuous clear interval.",
        ),
    ),
    query_level=4,
    judgment=FinalJudgment(
        kind="interior_events",
        shortcut="Test reflected visibility only at the start and end.",
        witness="B sees the tag at both ends but the moving sight ray crosses the opaque sleeve over an interior interval.",
    ),
    interfaces=("walk rail", "foreground sleeve", "silver face and tag mount"),
    source_positions=(2, 3, 4),
)
