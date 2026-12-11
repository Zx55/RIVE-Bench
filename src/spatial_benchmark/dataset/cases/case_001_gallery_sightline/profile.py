"""Evidence profile for the frozen gallery sightline originals."""

from spatial_benchmark.dataset.authoring.difficulty import (
    AliasWitness,
    DifficultyProfile,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "Floor markers, first movement joint, and tee-shaped west threshold grate.",
        "Near aperture bank, pier widths, and adjacent movement joints.",
        "Far aperture bank and floor-joint continuations.",
        "Two matching disc fronts and the terminal gallery floor.",
        "Tee grate, tile offset, and notched cover at the west turn.",
        "Notched west-turn cover and two bars on the same tile course.",
        "Offset bars and tabbed rear grate across the reverse displacement.",
        "Rear grate, reference stripe, and clip marking the rear disc.",
    ),
    steps=(
        Step("west", "B1", ("v1", "v5"), "Orient the west offset from the tee grate."),
        Step("turn", "B1", ("west", "v6"), "Carry the offset around the west turn."),
        Step("rear", "B1", ("turn", "v7"), "Apply the reversed offset into the rear."),
        Step(
            "disc",
            "B2",
            ("rear", "v4", "v8"),
            "Relate the rear clip to the row-5 disc in the front gallery.",
            AliasWitness(
                "Associate the rear clip with the identical row-13 disc.",
                "The two-bank sightline set changes from AC to BD in the paired return world.",
                "The tabbed grate and returned tile offset put the stripe on the row-5 side.",
                nonlocal_resolution=True,
            ),
        ),
        Step(
            "near_bank", "B1", ("v1", "v2"), "Orient the near bank in the marker frame."
        ),
        Step(
            "far_bank",
            "B1",
            ("near_bank", "v3"),
            "Register the farther, reverse-facing bank.",
        ),
        Step(
            "front_bays",
            "B1",
            ("far_bank", "v4"),
            "Extend the aligned floor grid to the bays.",
        ),
        Step(
            "clear_rays",
            "Q",
            ("disc", "near_bank", "far_bank", "front_bays"),
            "Check that each constant-height ray clears both openings and their piers.",
        ),
    ),
    query_level=3,
    interfaces=(
        "Near aperture bank",
        "Far aperture bank",
        "Viewing-room west threshold",
        "West return turn",
        "East return turn",
        "Rear-bay entry",
    ),
    topology="The staff return closes the loop between the marker frame and the rear bay.",
    packet_sha256="738e6cc3bdf16fc529876d1d7a2a916210b6a7f34c9b35c4b037fd548bba624e",
)
