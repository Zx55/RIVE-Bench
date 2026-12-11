"""Evidence profile for the five-image sightbank packet."""

from spatial_benchmark.dataset.authoring.difficulty import (
    DifficultyProfile,
    Step,
    score_profile,
)

PROFILE = DifficultyProfile(
    sources=(
        "Both parallel red stripes, their supported elevations, and the signed golden floor-row marks.",
        "Both orthogonal blue stripes, their supported elevations, and the longitudinal blue floor datum.",
        "The center mark, wide height ticks, and folding tile-width comparison on the brass height stand.",
        "A/B near and far rod endpoints and feet in the common marked tile chart.",
        "C/D near and far rod endpoints and feet in the common marked tile chart.",
    ),
    steps=(
        Step(
            "red_frame",
            "B1",
            ("v1", "v4"),
            "Read and place the two red stripe elevations and offsets in the numbered tile rows shared with the stage.",
        ),
        Step(
            "blue_frame",
            "B1",
            ("v2", "v5"),
            "Read and place the blue pair in the same signed longitudinal floor frame as the stage.",
        ),
        Step(
            "eye_level",
            "B1",
            ("v3",),
            "Read the brass center's height in matching tile-width vertical units.",
        ),
        Step(
            "red_plane",
            "I",
            ("red_frame",),
            "Recover the elevation plane that contains both red rail axes and the eye.",
        ),
        Step(
            "blue_plane",
            "I",
            ("blue_frame",),
            "Recover the independent elevation plane through the orthogonal blue axes and the eye.",
        ),
        Step(
            "eye_line",
            "J",
            ("red_plane", "blue_plane"),
            "Combine both apparent-line conditions to retain the admissible line of stations.",
        ),
        Step(
            "hidden_eye",
            "J",
            ("eye_line", "eye_level"),
            "Slice the line at the marked eye height and resolve the single station.",
        ),
        Step(
            "apparent_rod_crossings",
            "Q",
            ("hidden_eye", "v4", "v5"),
            "Transfer the recovered eye to the stage and test both strict interior parameters for each projected pair.",
        ),
    ),
    query_level=2,
    interfaces=(
        "Eye calibration bays share an ordered tile chart with both stage views.",
    ),
    topology="One connected scenic workshop with screened calibration alcoves and an open stage apron.",
    source_positions=(1, 2, 3, 4, 5),
    review_notes=(
        "Neither painted horizontal set-out line gives the eye location.",
        "The stripe axes constrain eye position, and the labeled rods provide a later finite-segment projection test.",
        "The compatible camera abstraction is a level square-tile ground chart with vertically banded mounts.",
    ),
    packet_sha256="b67cfe7547e19e0aa14ddc068c12a23a4fbd816286eeab889fd9876130572f46",
)

if __name__ == "__main__":
    print(score_profile(PROFILE))
    print(score_profile(PROFILE).total)
