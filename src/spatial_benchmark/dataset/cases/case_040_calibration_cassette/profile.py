"""Private evidence graph for the five sufficient source images."""

from spatial_benchmark.dataset.authoring.difficulty import (
    AliasWitness,
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    sources=(
        "Keyed top transmission film and the depth span of the cassette.",
        "Front carrier register, matching lettered centers and yellow radius reference.",
        "Keyed front transmission film.",
        "Rear carrier register and matching lettered centers, viewed from outside.",
        "Keyed side transmission film.",
    ),
    steps=(
        Step(
            "sphere_matches",
            "B2",
            ("v1", "v3", "v5"),
            "Recover the unique labeled-band exact cover.",
            AliasWitness(
                "The same width–depth and width–height spots admit a reassignment at widths 3 and 4.",
                "That alternative clears pass C, adding a wrong option.",
                "The side film fixes the depth–height pairs jointly.",
                nonlocal_resolution=True,
            ),
        ),
        Step(
            "carrier_register",
            "B1",
            ("v2", "v4"),
            "Use the physical amber end caps to reverse the rear chart and match letters.",
        ),
        Step(
            "pass_axes",
            "I",
            ("carrier_register", "v1"),
            "Transfer matching centers to the two depth endpoints.",
        ),
        Step(
            "sweeps",
            "Q",
            ("sphere_matches", "pass_axes"),
            "Test full finite-width straight sweeps against all spheres.",
        ),
    ),
    query_level=4,
    judgment=FinalJudgment(
        "interior_events",
        shortcut="Check clearance only at the two registered guide plates.",
        witness="Every guide endpoint is more than 100 mm from the balls. C and D come within 35 mm and 9 mm respectively inside the stroke, below the 56 mm combined radius.",
    ),
    source_positions=(1, 2, 3, 5, 6),
    packet_sha256="759aa3c5fa90a5eea5823940c703a8a2670d5e37027e275e8bec816e64340787",
)
