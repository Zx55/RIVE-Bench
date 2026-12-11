"""Fitted mechanism, view assignments, and exact world geometry."""

from spatial_benchmark.dataset.authoring.mechanical_register import (
    DARK,
    FLOORS,
    METAL,
    STUD,
    RegisterReading,
    bay_pair,
    drive_sample,
    foil,
    key,
    register,
)
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import (
    ORIGIN,
    UNIT,
    Plate,
    Point2,
    layout,
)

State = dict[str, int]
CASE_ID = "reversible_hot_zone_dwell"
QUERY = CASE_ID
TITLE = "Total heated dwell over an out-and-back cycle"
QUESTION = "Which samples spend a combined time longer than the marked dwell inside their heater while it is powered? The return goes through the same heater. Select all that apply."
OPTIONS = {"A": "Sample A", "B": "Sample B", "C": "Sample C", "D": "Sample D"}
FIELDS = (
    "shelf",
    "dwell",
    "circle_rate",
    "square_rate",
    "engaged",
    "aA",
    "bA",
    "aB",
    "bB",
    "aC",
    "bC",
    "aD",
    "bD",
    "pA",
    "qA",
    "pB",
    "qB",
    "pC",
    "qC",
    "pD",
    "qD",
    "minimum",
)
BASE = {
    "circle_rate": 1,
    "square_rate": 3,
    "engaged": 1,
    "dwell": 4,
    "minimum": 5,
    "shelf": 13,
    "aA": 1,
    "aB": 8,
    "aC": 7,
    "aD": 6,
    "bA": 10,
    "bB": 11,
    "bC": 9,
    "bD": 11,
    "pA": 6,
    "pB": 2,
    "pC": 1,
    "pD": 9,
    "qA": 20,
    "qB": 23,
    "qC": 15,
    "qD": 18,
}
TWIN = BASE | {"engaged": 0}
CONTROLS = {
    "omit_drive_calibration": (BASE | {"circle_rate": 3, "square_rate": 1}, "B"),
    "omit_heater_bodies": (BASE | {"aB": 5}, "AB"),
    "omit_power_cam": (BASE | {"pD": 5, "qD": 21}, "AD"),
    "omit_dose_criterion": (BASE | {"minimum": 2}, "ABD"),
    "omit_engagement": (TWIN, "B"),
}

LIMITS = {
    "shelf": (-2, 14),
    "dwell": (-2, 7),
    "circle_rate": (-2, 6),
    "square_rate": (-2, 6),
    "aA": (-2, 6),
    "bA": (-2, 12),
    "aB": (-2, 10),
    "bB": (-2, 13),
    "aC": (-2, 9),
    "bC": (-2, 11),
    "aD": (-2, 8),
    "bD": (-2, 13),
    "pA": (-2, 11),
    "qA": (-2, 22),
    "pB": (-2, 6),
    "qB": (-2, 25),
    "pC": (-2, 6),
    "qC": (-2, 17),
    "pD": (-2, 11),
    "qD": (-2, 20),
    "minimum": (-2, 6),
}


def carry(s: State, c: str) -> bool:
    inlet, outlet, on, off = (s[key + c] for key in ("a", "b", "p", "q"))
    return_rate = s["square_rate"] if s["engaged"] else s["circle_rate"]
    dwell, minimum, turn = (s[key] for key in ("dwell", "minimum", "shelf"))
    if not 0 <= inlet < outlet < turn or not 0 <= on < off:
        return False
    out = max(0, min(outlet, off) - max(inlet, on)) * return_rate
    return_enter = (turn + dwell) * return_rate + turn - outlet
    return_exit = (turn + dwell) * return_rate + turn - inlet
    back = max(
        0, min(return_exit, off * return_rate) - max(return_enter, on * return_rate)
    )
    return out + back > minimum * return_rate


def answer(state: State) -> str:
    return "".join(c for c in "ABCD" if carry(state, c))


def observed_drive(plate: Plate, state: State, anchor: Point2) -> None:
    readings = (("circle_rate", "ROUND SAMPLE"), ("square_rate", "SQUARE SAMPLE"))
    drive_sample(plate, state, anchor, readings, reverse=("circle_rate", "square_rate"))
    x, y = anchor
    key(plate, (x - 5.36, y), "circle")
    key(plate, (x + 5.36, y), "square")


def observed_engagement(state: State) -> Plate:
    """Show which keyed branch the carriage coupler physically reaches."""
    plate = Plate("Engaged return coupling", 15, 8)
    plate.rect((0, 0), (14.7, 7.7), FLOORS[1], depth=0.18, z=0.16)
    plate.label((0, 3.04), "INSTALLED RETURN COUPLING", size=0.5)
    for x, shape, name in ((-2.0, "circle", "ROUND"), (2.0, "square", "SQUARE")):
        plate.rect((x, 1.2), (2.28, 1.23), METAL, depth=0.34, z=0.40)
        key(plate, (x, 1.2), shape, scale=1.33)
        plate.label((x, 2.12), name, size=0.34)
    plate.rect((0, -1.11), (11.1, 0.48), METAL, depth=0.20, z=0.31)
    plate.label((0, -2.58), "CARRIAGE YOKE", size=0.39)
    plate.strip((0, -1.82), (0, -1.11), DARK, width=0.22, z=0.56)

    x = 2.0 if state["engaged"] else -2.0
    plate.rect((x, -0.13), (0.62, 2.17), DARK, depth=0.30, z=0.51)
    plate.stud("engaged", (x, -1.11), STUD, radius=0.15, z=0.70)
    plate.stud("coupler_left", (-6.0, -1.11), ORIGIN, radius=0.12, z=0.48)
    plate.stud("coupler_right", (6.0, -1.11), UNIT, radius=0.12, z=0.48)
    plate.measuring(
        "engaged",
        "engaged",
        "coupler_left",
        "coupler_right",
        axis="x",
        units=3,
        value=state["engaged"] + 1,
    )
    plate.measurements["engaged"]["start"] = -1
    return plate


def observed_bay_1(plate: Plate, state: State, anchor: Point2) -> None:
    bay_pair(
        plate,
        anchor,
        (state["aA"], state["bA"]),
        label="A / HEATER BODY ALONG GUIDE",
        direction_label="HEATER ACTIVE ONLY BETWEEN ENDS",
        window=True,
    )


def observed_bay_2(plate: Plate, state: State, anchor: Point2) -> None:
    bay_pair(
        plate,
        anchor,
        (state["pA"], state["qA"]),
        label="A / POWER CAM",
        direction_label="CONTACT FACES FIX THE POWER WINDOW",
        window=True,
    )


def observations(state: State) -> list[Plate]:
    return [
        register(
            "Reversing carriage and hard stop",
            (
                RegisterReading("shelf", "REVERSAL STATION", "stop"),
                RegisterReading("dwell", "DWELL AT TURN TIME TICKS", "stop"),
                RegisterReading("circle_rate", "ROUND · TRACK UNITS PER TICK", "gear"),
                RegisterReading("square_rate", "SQUARE · TRACK UNITS PER TICK", "gear"),
            ),
            state,
            LIMITS,
            note="OUTWARD: ONE TRACK UNIT PER TIME TICK",
            theme=0,
            illustration=observed_drive,
        ),
        register(
            "Heater bodies on the shared carriage guide",
            (
                RegisterReading("aA", "A HEATER ENTRY", "jaw"),
                RegisterReading("bA", "A HEATER EXIT", "jaw"),
                RegisterReading("aB", "B HEATER ENTRY", "jaw"),
                RegisterReading("bB", "B HEATER EXIT", "jaw"),
                RegisterReading("aC", "C HEATER ENTRY", "jaw"),
                RegisterReading("bC", "C HEATER EXIT", "jaw"),
                RegisterReading("aD", "D HEATER ENTRY", "jaw"),
                RegisterReading("bD", "D HEATER EXIT", "jaw"),
            ),
            state,
            LIMITS,
            note="SAME GUIDE ZERO FOR ALL HEATER SPANS",
            theme=1,
            illustration=observed_bay_1,
        ),
        register(
            "Power cam windows",
            (
                RegisterReading("pA", "A POWER ON TICK", "stop"),
                RegisterReading("qA", "A POWER OFF TICK", "stop"),
                RegisterReading("pB", "B POWER ON TICK", "stop"),
                RegisterReading("qB", "B POWER OFF TICK", "stop"),
                RegisterReading("pC", "C POWER ON TICK", "stop"),
                RegisterReading("qC", "C POWER OFF TICK", "stop"),
                RegisterReading("pD", "D POWER ON TICK", "stop"),
                RegisterReading("qD", "D POWER OFF TICK", "stop"),
            ),
            state,
            LIMITS,
            note="POWER TIMES REFER TO THE DRIVE START",
            theme=2,
            illustration=observed_bay_2,
        ),
        register(
            "Dose criterion timer",
            (RegisterReading("minimum", "MINIMUM DWELL TICKS", "stop"),),
            state,
            LIMITS,
            note="ADD POWERED TIME OVER BOTH PASSES",
            theme=3,
        ),
        observed_engagement(state),
        foil(
            "Detached heater and open terminals",
            identity="DISCONNECTED / THREE PINS",
            shape="triple",
            span=6.5,
            offsets=(-2.11, -0.13, 2.38),
            theme=0,
        ),
    ]


def geometry() -> Record:
    worlds = {"base": BASE, "twin": TWIN}
    return layout(FIELDS, worlds, lambda variant: observations(worlds[variant]), answer)
