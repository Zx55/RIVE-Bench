"""Reviewed evidence dependencies of the allotment area division."""

from spatial_benchmark.dataset.authoring.difficulty import DifficultyProfile, Step


PROFILE = DifficultyProfile(
    sources=(
        "The south threshold shows its isolated brass pin and two fixed paving index tiles.",
        "The plot plan shows the complete outlines and names of four beds between the same paving sides.",
        "The north threshold shows the other pin and two opposite registered index tiles.",
    ),
    steps=(
        Step(
            "paving",
            "B1",
            ("v1", "v2", "v3"),
            "Register both pins to the bed plan through the stable walkway edges and index squares.",
        ),
        Step(
            "cut",
            "I",
            ("paving",),
            "Draw the straight line between the registered brass centers across the four actual outlines.",
        ),
        Step(
            "difference",
            "Q",
            ("cut", "v2"),
            "Compare the normalized area difference on both sides for each complete bed.",
        ),
    ),
    source_positions=(2, 3, 4),
    query_level=2,
    packet_sha256="c4c14a92831a795a802b74e74be719f91c35be4b2a33b8f7e986f69209b2aa18",
    review_notes=(
        "The extra first picture shows the Onions tile approximately centered between side borders.",
        "The tile actually sits on the cut line and at the Onions bounding-box center. Subtracting the notch changes its split.",
        "East/west paving sides and different index colors anchor all three primary photos.",
    ),
)
