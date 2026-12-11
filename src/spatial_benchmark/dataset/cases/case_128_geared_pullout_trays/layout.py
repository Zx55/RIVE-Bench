"""Working rack pairs with sighted flag positions and a shared pull limit."""

from fractions import Fraction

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
    TEAL,
    WOOD,
    arrow,
    gear,
    offcut,
    rail,
    tag,
)

CASE_ID = "geared_pullout_trays"
TITLE = "Geared pull-out trays"
QUERY = CASE_ID
QUESTION = (
    "Pull the linked carriers from START to the marked stop. In which lanes does the "
    "teal carrier trip its flag first, with the amber carrier also tripping its flag "
    "before the pull stops? Select all that apply. One or more may be correct."
)
OPTIONS = {a: f"Lane {a}" for a in "ABCD"}
FIELDS = (
    "fast",
    "slow",
    "pull",
    *(a + side for a in "ABCD" for side in "ta"),
    "transfer",
    "second",
)
BASE = dict(zip(FIELDS, (24, 12, 10, 6, 4, 12, 4, 8, 11, 6, 8, 2, 6), strict=True))
TWIN = BASE | {"transfer": 4}
CONTROLS = {
    "late_transfer": (TWIN, "AD"),
    "constant_ratio": (BASE | {"second": 24}, "AD"),
    "earlier_c_flags": (BASE | {"Ct": 5, "Ca": 7}, "CD"),
    "shorter_stop": (BASE | {"pull": 7}, ""),
}


def teal_trip(state: dict[str, int], lane: str) -> Fraction:
    first_ratio = Fraction(state["fast"], state["slow"])
    at_transfer = state["transfer"] * first_ratio
    distance = state[lane + "t"]
    if distance <= at_transfer:
        return distance / first_ratio
    second_ratio = Fraction(state["second"], state["slow"])
    return state["transfer"] + (distance - at_transfer) / second_ratio


def answer(state: dict[str, int]) -> str:
    return "".join(
        lane
        for lane in "ABCD"
        if teal_trip(state, lane) < state[lane + "a"] < state["pull"]
    )


def drive(state: dict[str, int]) -> Plate:
    plate = Plate("Keyed working pinions and engaged racks", 18, 12)
    tag(plate, (0, 5.1), "PULL-OUT DRIVE", size=0.58)
    plate.rect((0, 1.0), (15.9, 6.7), ALLOY, depth=0.14, z=0.09)
    plate.rect((0, 2.2), (8.50, 0.35), BRASS, depth=0.13, z=0.20)
    for x, key, col in ((-4.2, "fast", TEAL), (4.2, "slow", AMBER)):
        teeth = state[key]
        radius = teeth * 0.085
        gear(plate, (x, 2.20), teeth, radius, color=col, keyed=True)
        track_y = 2.2 - radius * 1.1 - 0.14
        plate.rect((x, track_y - 0.17), (5.9, 0.36), col, depth=0.16, z=0.36)
        for i in range(15):
            plate.rect(
                (x - 2.8 + i * 0.4, track_y + 0.07),
                (0.17, 0.18),
                col,
                depth=0.14,
                z=0.40,
            )
        arrow(
            plate, (x - 1.55, track_y - 0.69), (x + 1.55, track_y - 0.69), BLACK, z=0.56
        )
        tag(plate, (x, 4.32), f"{teeth} TEETH", size=0.34, z=0.62)
    tag(plate, (0, 2.78), "KEYED SHAFT", size=0.31, z=0.49)
    for k, y, c in (("fast", -2.96, TEAL), ("slow", -4.33, AMBER)):
        rail(
            plate,
            k,
            y,
            ((k, state[k], c),),
            label="TEETH",
            start=-4.3,
            pitch=0.43,
            count=28,
        )
    return plate


def lanes(state: dict[str, int]) -> Plate:
    plate = Plate("Each mounted lane shown at its start detent", 18, 14)
    tag(plate, (0.3, 6.13), "TRIP FLAG LANES — START", size=0.50)
    tag(plate, (-5.35, 5.40), "CARRIER START", size=0.31)
    for j, a in enumerate("ABCD"):
        y = 4.22 - 2.70 * j
        plate.rect((0.4, y - 0.55), (14.2, 2.40), WOOD, depth=0.22, z=0.18)
        tag(plate, (-7.65, y - 0.45), a, size=0.51)
        for offset, kind, c in ((0.0, "t", TEAL), (-1.10, "a", AMBER)):
            rail(
                plate,
                a + kind,
                y + offset,
                ((a + kind, state[a + kind], c),),
                label="",
                start=-5.25,
                pitch=0.88,
                count=13,
            )
            plate.rect((-5.25, y + offset + 0.12), (0.45, 0.41), c, depth=0.16, z=0.40)
            px = -5.25 + 0.88 * state[a + kind]
            plate.rect((px, y + offset + 0.41), (0.34, 0.28), c, depth=0.19, z=0.41)
            plate.stud(a + kind, (px, y + offset + 0.11), c, radius=0.103, z=0.53)
    return plate


def stroke(state: dict[str, int]) -> Plate:
    plate = Plate("Amber input rack and pinned travel stop", 16, 9)
    tag(plate, (0, 2.9), "AMBER PULL LIMIT", size=0.57)
    plate.rect((0.0, 0.0), (12.0, 3.8), WOOD, depth=0.32, z=0.20)
    axis = Axis("pull", "x", -4.85, -0.04, 0.81, 12)
    axis.draw(plate, z=0.48)
    tag(plate, (-4.85, -0.89), "START", size=0.37, z=0.55)
    px = axis.point(state["pull"])[0]
    plate.rect((px, 0.62), (0.70, 0.60), AMBER, depth=0.21, z=0.46)
    axis.read(plate, "pull", state["pull"], 0.78, TEAL, z=0.60)
    tag(plate, (px, 1.34), "STOP", size=0.37, z=0.70)
    arrow(plate, (-4.55, -0.68), (-1.20, -0.68), BRASS, z=0.49)
    return plate


def transfer_clutch(state: dict[str, int]) -> Plate:
    plate = Plate("Installed take-over clutch and second teal pinion", 18, 11)
    tag(plate, (0, 4.76), "FITTED TAKE-OVER CLUTCH", size=0.53)
    plate.rect((0, 2.22), (13.2, 2.76), ALLOY, depth=0.14, z=0.09)
    plate.strip((-4.0, 2.22), (4.0, 2.22), BLACK, width=0.30, z=0.20)
    gear(
        plate,
        (-3.0, 2.22),
        state["second"],
        0.085 * state["second"],
        color=TEAL,
        keyed=True,
    )
    gear(
        plate,
        (3.0, 2.22),
        state["slow"],
        0.085 * state["slow"],
        color=AMBER,
        keyed=True,
    )
    tag(plate, (-3.1, 3.74), "TEAL AFTER TRANSFER", size=0.34, z=0.58)
    tag(plate, (3.05, 3.93), "AMBER PINION UNCHANGED", size=0.32, z=0.58)
    rail(
        plate,
        "transfer",
        -0.53,
        (("transfer", state["transfer"], AMBER),),
        label="AMBER TRAVEL AT TRANSFER",
        start=-4.1,
        pitch=0.75,
        count=10,
    )
    rail(
        plate,
        "second",
        -2.54,
        (("second", state["second"], TEAL),),
        label="INSTALLED TEAL TEETH AFTER TRANSFER",
        start=-4.1,
        pitch=0.45,
        count=25,
    )
    tag(
        plate,
        (0.0, -4.25),
        "TEAL ADVANCE CONTINUES FROM ITS CURRENT POSITION",
        size=0.31,
    )
    return plate


def geometry() -> Record:
    worlds = {"base": BASE, "twin": TWIN}
    return layout(
        FIELDS,
        worlds,
        lambda name: [
            drive(worlds[name]),
            lanes(worlds[name]),
            stroke(worlds[name]),
            offcut(
                "Loose keyed test gears on adjacent bench", "gear_cover", color=TEAL
            ),
            transfer_clutch(worlds[name]),
        ],
        answer,
    )
