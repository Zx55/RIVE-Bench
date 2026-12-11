"""Fitted mechanism, view assignments, and exact world geometry."""

from spatial_benchmark.dataset.authoring.mechanical_register import (
    RegisterReading,
    BRONZE,
    METAL,
    STUD,
    direction,
    drive_sample,
    foil,
    register,
)
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import (
    Plate,
    Point2,
    layout,
)

State = dict[str, int]
CASE_ID = "orthogonal_sled_crossing"
QUERY = CASE_ID
TITLE = "Orthogonal sled clearance under delayed drive"
QUESTION = "In which setups do the two sleds overlap for a positive time at the guide crossing before the stop? Both sleds have the marked half-length, and their widths across the guides can be ignored. Select all that apply."
OPTIONS = {"A": "Setup A", "B": "Setup B", "C": "Setup C", "D": "Setup D"}
FIELDS = (
    "v",
    "w",
    "delay",
    "aA",
    "pA",
    "bA",
    "qA",
    "aB",
    "pB",
    "bB",
    "qB",
    "aC",
    "pC",
    "bC",
    "qC",
    "aD",
    "pD",
    "bD",
    "qD",
    "width",
    "cut",
    "contact",
    "hold",
)
BASE = {
    "v": 2,
    "w": 3,
    "delay": 2,
    "width": 2,
    "cut": 7,
    "contact": 3,
    "hold": 4,
    "aA": 7,
    "aB": 2,
    "aC": 0,
    "aD": 4,
    "bA": 1,
    "bB": 7,
    "bC": 7,
    "bD": 4,
    "pA": 24,
    "pB": 12,
    "pC": 6,
    "pD": 16,
    "qA": 21,
    "qB": 16,
    "qC": 21,
    "qD": 16,
}
TWIN = BASE | {"hold": 0}
CONTROLS = {
    "omit_view_1": (BASE | {"v": 3}, "C"),
    "omit_view_2": (BASE | {"pD": 22}, "C"),
    "omit_view_3": (BASE | {"cut": 10}, "ACD"),
    "omit_view_4": (TWIN, "BD"),
}

LIMITS = {
    "v": (-2, 6),
    "w": (-2, 6),
    "delay": (-2, 6),
    "aA": (-2, 9),
    "pA": (-2, 26),
    "bA": (-2, 6),
    "qA": (-2, 23),
    "aB": (-2, 6),
    "pB": (-2, 14),
    "bB": (-2, 9),
    "qB": (-2, 22),
    "aC": (-2, 6),
    "pC": (-2, 19),
    "bC": (-2, 9),
    "qC": (-2, 23),
    "aD": (-2, 6),
    "pD": (-2, 19),
    "bD": (-2, 6),
    "qD": (-2, 16),
    "width": (-2, 7),
    "cut": (-2, 11),
    "contact": (-1, 9),
    "hold": (-1, 9),
}


def rendezvous(s: State, c: str) -> bool:
    first, second, crossing_first, crossing_second = (
        s[key + c] for key in ("a", "b", "p", "q")
    )
    v, w, delay, half = (s[key] for key in ("v", "w", "delay", "width"))
    i, j = crossing_first - first, crossing_second - second + delay * w
    has_hold = first < s["contact"] < crossing_first - half
    hold = s["hold"] if has_hold else 0

    # Both center ticks below are multiplied by v*w. The fitted trigger is clear
    # of every crossing by more than the corresponding first sled half-length.
    first_center, second_center = i * w + hold * v * w, j * v
    both_enter = max(first_center - half * w, second_center - half * v)
    both_leave = min(
        first_center + half * w, second_center + half * v, s["cut"] * v * w
    )
    return i > 0 and j > delay * w and max(0, both_enter) < both_leave


def answer(state: State) -> str:
    return "".join(c for c in "ABCD" if rendezvous(state, c))


def observed_drive(plate: Plate, state: State, anchor: Point2) -> None:
    drive_sample(plate, state, anchor, (("v", "FIRST AXIS"), ("w", "SECOND AXIS")))


def observed_bay_1(plate: Plate, state: State, anchor: Point2) -> None:
    x, y = anchor
    plate.rect((x, y), (7.6, 0.27), METAL, depth=0.18, z=0.48)
    plate.rect((x, y), (0.26, 1.78), METAL, depth=0.18, z=0.49)
    plate.disk((x, y), 0.11, STUD, z=0.54)
    plate.rect(
        (x - (state["pA"] - state["aA"]) / 10, y),
        (0.16, 0.20),
        BRONZE,
        depth=0.17,
        z=0.59,
    )
    plate.rect(
        (x, y - (state["qA"] - state["bA"]) / 20),
        (0.18, 0.25),
        BRONZE,
        depth=0.16,
        z=0.59,
    )
    direction(plate, (x - 2.2, y + 0.34), (x - 0.6, y + 0.34))
    direction(plate, (x + 0.38, y - 0.79), (x + 0.38, y + 0.69))
    plate.label((x + 2.42, y + 0.62), "ORTHOGONAL GUIDES / SAME CROSSING", size=0.26)
    plate.label((x + 2.42, y - 0.61), "A STARTS MARKED ON THE SEPARATE AXES", size=0.22)


def observed_pause(plate: Plate, state: State, anchor: Point2) -> None:
    x, y = anchor
    origin = x - 3.6
    contact = origin + 0.75 * state["contact"]
    plate.rect((x, y), (8.4, 0.45), METAL, depth=0.18, z=0.42)
    for tick in range(10):
        plate.rect((origin + tick * 0.75, y), (0.026, 0.34), STUD, depth=0.03, z=0.53)
    plate.rect((contact, y + 0.17), (0.25, 0.71), BRONZE, depth=0.16, z=0.60)
    plate.disk((contact, y + 0.40), 0.13, STUD, z=0.70)
    plate.label((origin, y - 0.44), "0", size=0.23)
    plate.label((x + 3.75, y - 0.44), "SINGLE TRIP", size=0.24)
    direction(plate, (x - 3.55, y + 0.64), (x + 3.60, y + 0.64))


def observations(state: State) -> list[Plate]:
    return [
        register(
            "Orthogonal indexed drive sample",
            (
                RegisterReading("v", "FIRST SLED RATE", "gear"),
                RegisterReading("w", "SECOND SLED RATE", "gear"),
                RegisterReading("delay", "SECOND START DELAY", "stop"),
            ),
            state,
            LIMITS,
            note="START DELAY ON SECOND PART ONLY",
            theme=0,
            illustration=observed_drive,
        ),
        register(
            "Crossed sled guides and their starts",
            (
                RegisterReading("aA", "A FIRST START", "sled"),
                RegisterReading("pA", "A FIRST CROSSING", "stop"),
                RegisterReading("bA", "A SECOND START", "sled"),
                RegisterReading("qA", "A SECOND CROSSING", "stop"),
                RegisterReading("aB", "B FIRST START", "sled"),
                RegisterReading("pB", "B FIRST CROSSING", "stop"),
                RegisterReading("bB", "B SECOND START", "sled"),
                RegisterReading("qB", "B SECOND CROSSING", "stop"),
                RegisterReading("aC", "C FIRST START", "sled"),
                RegisterReading("pC", "C FIRST CROSSING", "stop"),
                RegisterReading("bC", "C SECOND START", "sled"),
                RegisterReading("qC", "C SECOND CROSSING", "stop"),
                RegisterReading("aD", "D FIRST START", "sled"),
                RegisterReading("pD", "D FIRST CROSSING", "stop"),
                RegisterReading("bD", "D SECOND START", "sled"),
                RegisterReading("qD", "D SECOND CROSSING", "stop"),
            ),
            state,
            LIMITS,
            note="DATUMS ARE LOCAL TO THEIR OWN ORTHOGONAL GUIDES",
            theme=1,
            illustration=observed_bay_1,
        ),
        register(
            "Sled half-length and master stop",
            (
                RegisterReading("width", "SLED HALF-LENGTH", "jaw"),
                RegisterReading("cut", "SYNC DRIVE STOP TIME", "stop"),
            ),
            state,
            LIMITS,
            note="EQUAL SLED HALF-LENGTHS / COMMON CUTOFF CLOCK",
            theme=2,
        ),
        register(
            "First guide pause cam",
            (
                RegisterReading("contact", "FORWARD TRIP COORDINATE", "stop"),
                RegisterReading("hold", "PAUSE AFTER TRIP / TICKS / 0 BYPASS", "gear"),
            ),
            state,
            LIMITS,
            note="TRIPS ONCE AS THE FIRST SLED CENTER CROSSES THE CONTACT",
            theme=0,
            fitting="fork",
            illustration=observed_pause,
        ),
        foil(
            "Parallel fixture removed",
            identity="PARALLEL STAND / SLOTTED PAD",
            shape="slot",
            span=8.8,
            offsets=(-3.06, 1.49, 3.29),
            theme=2,
        ),
    ]


def geometry() -> Record:
    worlds = {"base": BASE, "twin": TWIN}
    return layout(FIELDS, worlds, lambda variant: observations(worlds[variant]), answer)
