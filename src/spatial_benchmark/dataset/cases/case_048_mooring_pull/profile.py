"""Provisional four-view source graph for the mooring test."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    Step,
    score_profile,
)

PROFILE = DifficultyProfile(
    sources=(
        "The red approach from the registered ring into the first guide.",
        "The teal approach from the registered ring into its first guide.",
        "The rear service bays showing the colored hanging cords and their equal-weight block counts.",
        "All eight colored and lettered replacement eyes plus the common center cap and deck datum.",
    ),
    steps=(
        Step(
            "red_bearing",
            "B1",
            ("v1", "v4"),
            "Place the oriented red cord ray in the common signed paving frame.",
        ),
        Step(
            "teal_bearing",
            "B1",
            ("v2", "v4"),
            "Place the oriented teal cord ray in the same frame.",
        ),
        Step(
            "load_bindings",
            "B0",
            ("v1", "v2", "v3"),
            "Bind the two load counts to the two physically independent cord paths.",
        ),
        Step(
            "red_force",
            "I",
            ("red_bearing", "load_bindings"),
            "Transfer the single block's tension to the red unit ray.",
        ),
        Step(
            "teal_force",
            "I",
            ("teal_bearing", "load_bindings"),
            "Transfer the tandem load's tension to the teal unit ray.",
        ),
        Step(
            "hidden_force",
            "I",
            ("red_force", "teal_force"),
            "Add the two measured force vectors and negate the sum to recover the unchanged hidden force.",
        ),
        Step(
            "two_ray_sectors",
            "Q",
            ("hidden_force", "v4"),
            "Test whether the opposite ray lies strictly within both boundaries of each replacement sector.",
        ),
    ),
    query_level=2,
    source_positions=(1, 2, 3, 4),
    packet_sha256="fae6c9d233d07161a82091840f6f0c6ce8fe48ba0fa28bf2b92aab9d7394d597",
    review_notes=(
        "One paved quay test station with front guide lanes and rear loading bays.",
        "The named block count fixes each rope's magnitude. Rope segment length does not supply tension.",
        "Floor-frame registration uses the same cover lip and marked paving across the initial and later phases.",
    ),
)

if __name__ == "__main__":
    print(score_profile(PROFILE))
    print(score_profile(PROFILE).total)
