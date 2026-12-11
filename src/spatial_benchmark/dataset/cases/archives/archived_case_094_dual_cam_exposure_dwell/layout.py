"""Fitted mechanism, view assignments, and exact world geometry."""

from spatial_benchmark.dataset.authoring.mechanical_register import (
    DARK,
    FLOORS,
    METAL,
    RegisterReading,
    bay_pair,
    foil,
    register,
)
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import (
    CREAM,
    Plate,
    Point2,
    layout,
)

State = dict[str, int]
CASE_ID = "dual_cam_exposure_dwell"
QUERY = CASE_ID
TITLE = "Synchronized double-cam exposure dwell"
QUESTION = "Which stations allow an uninterrupted exposure longer than the duration on the timer? Both blocking cams must be clear while the exposure is taken, and operation stops at the cutoff. Select all that apply."
OPTIONS = {"A": "Station A", "B": "Station B", "C": "Station C", "D": "Station D"}
FIELDS = (
    "left_rate",
    "right_rate",
    "aA",
    "pA",
    "aB",
    "pB",
    "aC",
    "pC",
    "aD",
    "pD",
    "bA",
    "qA",
    "bB",
    "qB",
    "bC",
    "qC",
    "bD",
    "qD",
    "duration",
    "cut",
    "square_first",
)
BASE = {
    "left_rate": 2,
    "right_rate": 3,
    "duration": 2,
    "cut": 8,
    "aA": 14,
    "aB": 2,
    "aC": 10,
    "aD": 8,
    "bA": 14,
    "bB": 14,
    "bC": 5,
    "bD": 4,
    "pA": 6,
    "pB": 10,
    "pC": 8,
    "pD": 11,
    "qA": 18,
    "qB": 17,
    "qC": 11,
    "qD": 18,
    "square_first": 1,
}
TWIN = BASE | {"square_first": 0}
CONTROLS = {
    "omit_view_1": (BASE | {"right_rate": 4}, "D"),
    "omit_view_2": (BASE | {"pC": 5}, "D"),
    "omit_view_3": (BASE | {"qC": 4}, "D"),
    "omit_view_4": (BASE | {"duration": 3}, "D"),
    "omit_view_6": (TWIN, "D"),
    "at_dwell_threshold": (BASE | {"pC": 6}, "D"),
    "above_dwell_threshold": (BASE | {"pC": 7}, "CD"),
}

PEG_COLOR = (234, 194, 125)
PEG_OFFSETS = ((-0.37, 0.20), (0, 0), (0.37, 0.20))
BENCH_LOCATORS = ((-3.5, 1.85), (3.5, 1.85))
FITTED_LOCATORS = ((-2.98, 1.27), (-2.98, -1.27))

LIMITS = {
    "left_rate": (-2, 6),
    "right_rate": (-2, 6),
    "aA": (-2, 16),
    "pA": (-2, 8),
    "aB": (-2, 6),
    "pB": (-2, 13),
    "aC": (-2, 12),
    "pC": (-2, 10),
    "aD": (-2, 10),
    "pD": (-2, 13),
    "bA": (-2, 16),
    "qA": (-2, 20),
    "bB": (-2, 16),
    "qB": (-2, 19),
    "bC": (-2, 7),
    "qC": (-2, 13),
    "bD": (-2, 6),
    "qD": (-2, 20),
    "duration": (-2, 6),
    "cut": (-2, 11),
}


def fitted_rates(state: State) -> tuple[int, int]:
    left, right = state["left_rate"], state["right_rate"]
    return (right, left) if state["square_first"] == 1 else (left, right)


def masks(s: State, c: str) -> bool:
    first, second, width_first, width_second = (
        s[key + c] for key in ("a", "b", "p", "q")
    )
    v, w = fitted_rates(s)
    # Express both windows in shared units, each equal to 1 / (v*w) clock ticks.
    earliest = max(first * w, second * v)
    latest = min(
        (first + width_first) * w, (second + width_second) * v, s["cut"] * v * w
    )
    return latest - earliest > s["duration"] * v * w


def answer(state: State) -> str:
    return "".join(c for c in "ABCD" if masks(state, c))


def cassette(plate: Plate, at: Point2, *, fork: bool) -> None:
    """The shape of the locator block identifies the interchangeable cassette."""
    x, y = at
    plate.rect(at, (2.55, 1.06), METAL, depth=0.37, z=0.58)
    plate.rect((x + 1.20, y), (0.22, 1.08), DARK, depth=0.41, z=0.61)
    plate.rect((x - 1.20, y), (0.22, 1.08), DARK, depth=0.41, z=0.61)
    if fork:
        plate.rect((x, y - 0.22), (0.96, 0.19), DARK, depth=0.17, z=0.815)
        for dx in (-0.37, 0.37):
            plate.rect((x + dx, y + 0.06), (0.22, 0.74), DARK, depth=0.17, z=0.80)
    else:
        plate.rect(at, (0.78, 0.78), DARK, depth=0.17, z=0.80)

    indexes = (0, 2) if fork else (1,)
    for index in indexes:
        dx, dy = PEG_OFFSETS[index]
        plate.stud(
            f"peg_{x}_{y}_{index}", (x + dx, y + dy), PEG_COLOR, radius=0.087, z=0.92
        )


def observed_drive(plate: Plate, _state: State, _anchor: Point2) -> None:
    assemblies = zip(BENCH_LOCATORS, (True, False), ("LEFT", "RIGHT"), strict=True)
    for at, fork, name in assemblies:
        cassette(plate, at, fork=fork)
        x, y = at
        plate.label((x, y - 0.86), name + " CASSETTE", size=0.30)


def fitted_linkage(state: State) -> Plate:
    plate = Plate("Fitted cam linkage", 17, 8.9)
    plate.rect((0, 0), (16.7, 8.58), FLOORS[0], depth=0.18, z=0.16)
    plate.label((0, 3.66), "FITTED CAM LINKAGE", size=0.51)
    plate.rect((-5.87, 0), (1.4, 4.18), DARK, depth=0.33, z=0.44)
    plate.label((-5.87, -2.55), "COMMON INPUT", size=0.28)

    square_first = state["square_first"] == 1
    assemblies = zip(
        FITTED_LOCATORS,
        ("FIRST CAM", "SECOND CAM"),
        (not square_first, square_first),
        strict=True,
    )
    for at, cam, fork in assemblies:
        _, y = at
        plate.strip((-5.78, y), (4.46, y), DARK, width=0.32, z=0.48)
        plate.strip((-5.04, y), (4.35, y), METAL, width=0.18, z=0.55)
        for x in (-4.76, -1.07, 2.43):
            plate.rect((x, y), (0.32, 0.67), METAL, depth=0.32, z=0.52)
        cassette(plate, at, fork=fork)
        plate.rect((4.5, y), (3.21, 1.43), METAL, depth=0.43, z=0.49)
        plate.rect((4.5, y), (2.68, 0.90), DARK, depth=0.20, z=0.73)
        plate.label((4.5, y), cam, size=0.31, color=CREAM, z=0.86)

    return plate


def observed_bay_1(plate: Plate, state: State, anchor: Point2) -> None:
    bay_pair(
        plate,
        anchor,
        (state["aA"], state["aA"] + state["pA"]),
        label="A / FIRST CAM WINDOW",
        direction_label="LEADING EDGE + WINDOW LENGTH",
        window=True,
    )


def observed_bay_2(plate: Plate, state: State, anchor: Point2) -> None:
    bay_pair(
        plate,
        anchor,
        (state["bA"], state["bA"] + state["qA"]),
        label="A / SECOND CAM WINDOW",
        direction_label="LEADING EDGE + WINDOW LENGTH",
        window=True,
    )


def observations(state: State) -> list[Plate]:
    return [
        register(
            "Bench test of drive cassettes",
            (
                RegisterReading(
                    "left_rate", "LEFT CASSETTE ADVANCE PER INPUT TICK", "gear"
                ),
                RegisterReading(
                    "right_rate", "RIGHT CASSETTE ADVANCE PER INPUT TICK", "gear"
                ),
            ),
            state,
            LIMITS,
            note="BOTH CAMS START AT THEIR SHOWN ZERO",
            theme=0,
            illustration=observed_drive,
        ),
        register(
            "Travel between the first cam edges",
            (
                RegisterReading("aA", "A LEADING CLEAR EDGE", "jaw"),
                RegisterReading("pA", "A CLEAR CAM LENGTH", "jaw"),
                RegisterReading("aB", "B LEADING CLEAR EDGE", "jaw"),
                RegisterReading("pB", "B CLEAR CAM LENGTH", "jaw"),
                RegisterReading("aC", "C LEADING CLEAR EDGE", "jaw"),
                RegisterReading("pC", "C CLEAR CAM LENGTH", "jaw"),
                RegisterReading("aD", "D LEADING CLEAR EDGE", "jaw"),
                RegisterReading("pD", "D CLEAR CAM LENGTH", "jaw"),
            ),
            state,
            LIMITS,
            note="FROM CAM ZERO TO FIRST CLEAR EDGE / THEN CLEAR LENGTH",
            theme=1,
            illustration=observed_bay_1,
        ),
        register(
            "Travel between the second cam edges",
            (
                RegisterReading("bA", "A LEADING CLEAR EDGE", "jaw"),
                RegisterReading("qA", "A CLEAR CAM LENGTH", "jaw"),
                RegisterReading("bB", "B LEADING CLEAR EDGE", "jaw"),
                RegisterReading("qB", "B CLEAR CAM LENGTH", "jaw"),
                RegisterReading("bC", "C LEADING CLEAR EDGE", "jaw"),
                RegisterReading("qC", "C CLEAR CAM LENGTH", "jaw"),
                RegisterReading("bD", "D LEADING CLEAR EDGE", "jaw"),
                RegisterReading("qD", "D CLEAR CAM LENGTH", "jaw"),
            ),
            state,
            LIMITS,
            note="FROM CAM ZERO TO FIRST CLEAR EDGE / THEN CLEAR LENGTH",
            theme=2,
            illustration=observed_bay_2,
        ),
        register(
            "Exposure timer and hard cutoff",
            (
                RegisterReading("duration", "REQUIRED DWELL", "stop"),
                RegisterReading("cut", "CUTOFF TIME", "stop"),
            ),
            state,
            LIMITS,
            note="DRIVE CLOCK ZERO IS SHARED",
            theme=3,
        ),
        foil(
            "Spare test cam",
            identity="NO WORKING AXLE / ROUND SOCKET",
            shape="circle",
            span=4.9,
            offsets=(-1.1, 0.45, 1.37),
            theme=0,
        ),
        fitted_linkage(state),
    ]


def geometry() -> Record:
    worlds = {"base": BASE, "twin": TWIN}
    return layout(FIELDS, worlds, lambda variant: observations(worlds[variant]), answer)
