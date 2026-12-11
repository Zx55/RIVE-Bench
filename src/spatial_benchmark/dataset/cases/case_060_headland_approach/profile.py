"""Evidence dependencies for the five photographed shore-bell roles."""

from spatial_benchmark.dataset.authoring.difficulty import (
    AliasWitness,
    DifficultyProfile,
    Step,
    score_profile,
)

PROFILE = DifficultyProfile(
    sources=(
        "Four grounded round mounts with repeated two- and three-pin keys, the red/teal/zinc frame sequence and the shared floor mark rectangle.",
        "The ordered vertices and arrows of A and B, and the complete square-bay corner key set.",
        "The ordered vertices and arrows of C and D, and the same forecourt keys.",
        "Looking in under the red end-sill, brass in front of the medial teal mullion.",
        "Tight inspection view of the actual shaft collar isolates its fitted pin pattern.",
    ),
    steps=(
        Step(
            "mount_sides",
            "I",
            ("v1",),
            "Locate both available level mount centers on each side and read their pin patterns.",
        ),
        Step(
            "cover_order",
            "I",
            ("v4",),
            "Find the ordinal bell/mullion depth from their contested bronze and teal pixels.",
        ),
        Step(
            "bank",
            "B2",
            ("mount_sides", "cover_order"),
            "Bind the occupied pair to the red side by identifying the fixed red, teal and zinc frames.",
            AliasWitness(
                "Install the two-pin collar on the zinc side under the same opaque cladding.",
                "Walks A and B approach instead of A and C.",
                "The red-end opening shows brass in front of the central vertical mullion.",
            ),
        ),
        Step(
            "binding",
            "B2",
            ("bank", "mount_sides", "v5"),
            "Use the fitted pin pattern to distinguish two possible mounts on the correctly registered side.",
            AliasWitness(
                "The other red-side mount has a plausible matched silhouette at the axial window.",
                "The alternate collar makes D approach as well.",
                "The fitted shaft collar has two pin heads, matching exactly one base on each side.",
            ),
        ),
        Step(
            "west_keys",
            "B1",
            ("v1", "v2"),
            "Register the red-side ground point against the four recurring forecourt keys in the western screenshot.",
        ),
        Step(
            "east_keys",
            "B1",
            ("v1", "v3"),
            "Register the same physical ground chart in the eastern screenshot.",
        ),
        Step(
            "common_targets",
            "J",
            ("binding", "west_keys", "east_keys"),
            "Transfer the chosen round base into both known straight-down walk planes.",
        ),
        Step(
            "continuous_approach",
            "Q",
            ("common_targets", "v2", "v3"),
            "Check every point of each prescribed marked walk by testing each arriving leg relative to its perpendicular foot.",
        ),
    ),
    query_level=4,
    source_positions=(1, 2, 3, 4, 5),
    review_notes=(
        "Side and fitted collar independently constrain the hidden mount. The route itself is already marked and carries no separate layout-path credit.",
        "Both A/B and C/D chart registrations are required. The visible colored floor marks correspond to those beside the two bases.",
        "A and B have the same 9, 6 and 4.5 m vertex radii. B's last leg gets farther over its final 1.98 m. All four walks pass both the endpoint-only and all-junction checks.",
    ),
    packet_sha256="eda8a7837cb5a934a5947e6a775abb42f6409cf5bea4475511aec4144a84f8f4",
)

if __name__ == "__main__":
    print(score_profile(PROFILE))
    print(score_profile(PROFILE).total)
