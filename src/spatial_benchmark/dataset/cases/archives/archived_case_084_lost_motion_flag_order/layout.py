"""Indexed working geometry and its independent photographed datums."""

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import (
    BRASS,
    Plate,
    layout,
)
from spatial_benchmark.dataset.authoring.survey_exhibit.survey_features import Axis
from spatial_benchmark.dataset.authoring.workshop_fixture.marking import (
    ALLOY,
    AMBER,
    BLACK,
    BLUE,
    IRON,
    RED,
    TEAL,
    arrow,
    gear,
    offcut,
    rail,
    tag,
)

CASE_ID = "lost_motion_flag_order"
TITLE = "Lost-motion flag order"
QUERY = CASE_ID
QUESTION = (
    "In which setups does the red flag trip after blue and before amber as the handle is pushed?"
    + " Select all that apply. One or more may be correct."
)
OPTIONS = {letter: f"Setup {letter}" for letter in "ABCD"}

FIELDS = ("fast", "direct", "delay", "blue", "amber", *"ABCD")
BASE = dict(zip(FIELDS, (24, 12, 4, 8, 17, 2, 8, 10, 12), strict=True))
TWIN = BASE | {"delay": 10}
CONTROLS = {
    "long_take_up": (TWIN, "A"),
    "immediate_red": (BASE | {"delay": 0}, "CD"),
    "equal_output": (BASE | {"fast": 12}, ""),
    "earlier_amber": (BASE | {"amber": 15}, "BC"),
}


def answer(state: dict[str, int]) -> str:
    f, d = state["fast"], state["direct"]
    return "".join(
        a
        for a in "ABCD"
        if state["blue"] * f
        < state["delay"] * f + 2 * state[a] * d
        < state["amber"] * f
    )


def drive(state: dict[str, int]) -> Plate:
    plate = Plate(
        "Mounted gear pair with shared shaft and opposite rack gauges", 18, 12
    )
    tag(plate, (0, 5.05), "COMMON HANDLE / TWO OUTPUTS", size=0.48)
    plate.rect((0, 1.09), (15.8, 6.2), ALLOY, depth=0.12, z=0.09)
    plate.rect((0, 2.02), (8.0, 0.38), BRASS, depth=0.18, z=0.18)
    for x, name, y, col in ((-4, "fast", -2.86, RED), (4, "direct", -4.24, BLUE)):
        n = state[name]
        radius = n * 0.088
        gear(plate, (x, 2.02), n, radius, color=col, keyed=True)
        at = 2.02 - 1.09 * radius - 0.06
        plate.rect((x, at - 0.21), (5.3, 0.34), col, depth=0.18, z=0.29)
        for j in range(15):
            plate.rect((x - 2.5 + 0.36 * j, at), (0.14, 0.17), col, depth=0.12, z=0.38)
        rail(
            plate,
            name,
            y,
            ((name, n, col),),
            label="TEETH",
            start=-5.23,
            pitch=0.45,
            count=28,
        )
    tag(plate, (4.0, -0.49), "SHARED BLUE / AMBER RACK", size=0.31)
    return plate


def trips(state: dict[str, int]) -> Plate:
    plate = Plate("Trip flag rack scales", 18, 15)
    tag(plate, (0, 6.3), "RED FLAG SCALES / FULL PITCHES", size=0.49)
    for i, a in enumerate("ABCD"):
        y = 4.6 - 1.73 * i
        rail(
            plate,
            a,
            y,
            ((a, state[a], RED),),
            label=a,
            start=-5.6,
            pitch=0.58,
            count=17,
        )
        x = -5.6 + 0.58 * state[a]
        plate.rect((x, y + 0.51), (0.34, 0.40), RED, depth=0.19, z=0.51)
    for i, f in enumerate(("blue", "amber")):
        y = -2.87 - 1.42 * i
        c = (BLUE, AMBER)[i]
        rail(
            plate,
            f,
            y,
            ((f, state[f], c),),
            label=f.upper(),
            start=-5.6,
            pitch=0.58,
            count=19,
        )
        x = -5.6 + 0.58 * state[f]
        plate.rect((x, y + 0.51), (0.34, 0.40), c, depth=0.19, z=0.51)
    tag(plate, (0, -5.58), "BLUE AND AMBER SCALES / HALF PITCHES", size=0.35)
    return plate


def joint(state: dict[str, int]) -> Plate:
    plate = Plate("Installed slotted joint with keyed driver pin", 17, 10)
    tag(plate, (0, 3.88), "RED TAKE-UP SLOT", size=0.54)
    x = -5.0
    axis = Axis("slot", "x", x, -1.85, 0.88, 12)
    axis.draw(plate, z=0.32)
    plate.rect(
        ((x + axis.point(state["delay"])[0]) / 2, 0.5),
        (state["delay"] * 0.88 + 0.52, 0.74),
        IRON,
        depth=0.18,
        z=0.43,
    )
    plate.strip((x, 0.5), axis.point(state["delay"], 0.5), BLACK, width=0.28, z=0.56)
    plate.disk((x, 0.5), 0.22, BRASS, z=0.61)
    axis.read(plate, "delay", state["delay"], 0.5, RED, z=0.63)
    tag(plate, (x, 1.23), "START PIN", size=0.35)
    tag(plate, (axis.point(state["delay"])[0], 1.25), "NEAR STOP FACE", size=0.32)
    tag(plate, (0, -2.97), "INPUT HALF PITCHES", size=0.35)
    arrow(plate, (x, -0.63), (x + 2.05, -0.63), TEAL, z=0.34)
    return plate


def geometry() -> Record:
    worlds = {"base": BASE, "twin": TWIN}
    return layout(
        FIELDS,
        worlds,
        lambda v: [
            drive(worlds[v]),
            trips(worlds[v]),
            joint(worlds[v]),
            offcut(
                "Unused fitted slide with square key and no carriage",
                "gear_cover",
                color=BLUE,
            ),
        ],
        answer,
    )
