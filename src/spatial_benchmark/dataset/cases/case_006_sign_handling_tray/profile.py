"""Evidence profile for the frozen sign handling tray originals."""

from spatial_benchmark.dataset.authoring.difficulty import DifficultyProfile, Step

PROFILE = DifficultyProfile(
    sources=(
        "First active eyelet and plumb cord with the red diamonds and clipped corner.",
        "Second plumb cord and the same keyed sign-face landmarks.",
        "Sign dry fit referenced to the blue dots and red triangle on the tray.",
        "Visible numbered sockets and the matching tray inlays.",
    ),
    steps=(
        Step(
            "sign_frame",
            "B1",
            ("v1", "v2"),
            "Rotate both measured gravity lines into one handed sign-face frame.",
        ),
        Step(
            "mass_center",
            "J",
            ("sign_frame", "v1", "v2"),
            "Use both gravity lines to localize the hidden center of mass.",
        ),
        Step(
            "tray_projection",
            "B1",
            ("mass_center", "v3"),
            "Transfer the point into the registered orientation of the sign in its dry fit.",
        ),
        Step(
            "rail_frame",
            "B0",
            ("v3", "v4"),
            "Register the empty tray and the numbered sockets by the keyed inlays.",
        ),
        Step(
            "rail_pairs",
            "Q",
            ("tray_projection", "rail_frame"),
            "Test strict bracketing by each pair of numbered rail centerlines.",
        ),
    ),
    query_level=1,
    review_notes=("Substituting the outline centroid gives a different rail set.",),
    packet_sha256="7b97188ab27b9402bbb3e61d857c96b2a3528354cfc0ae649531af4b6e386160",
)
