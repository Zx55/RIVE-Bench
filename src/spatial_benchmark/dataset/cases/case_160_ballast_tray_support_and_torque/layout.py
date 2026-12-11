"""Author-defined geometry with registered photographed marks."""

from pathlib import Path

from spatial_benchmark.dataset.artifacts import read_json
from spatial_benchmark.dataset.authoring.mechanical_register import (
    BRONZE,
    DARK,
    FLOORS,
    METAL,
    STUD,
    WOOD,
    RegisterReading,
    key,
    register,
)
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import (
    ORIGIN,
    UNIT,
    Plate,
    Point2,
)

CASE_ID = "ballast_tray_support_and_torque"
TITLE = "Keyed ballast tray over bearing pads"
QUERY = CASE_ID
QUESTION = "Which load positions keep the center of mass of the tray, installed ballast, and workpiece strictly inside the support footprint and the workpiece torque below the hinge limit? Use the workpiece load times its distance from the hinge axis. Select all that apply."
OPTIONS = {"A": "Position A", "B": "Position B", "C": "Position C", "D": "Position D"}

CONFIG = Path(__file__).with_name("geometry.json")
_DATA = read_json(CONFIG)
BASE = {
    "tray": 3,
    "load": 4,
    "ballast": 2,
    "baly": -2,
    "rail": 1,
    "seat": 1,
    "Ax": 0,
    "Ay": 1,
    "Bx": 3,
    "By": 1,
    "Cx": -3,
    "Cy": 1,
    "Dx": 0,
    "Dy": 7,
    "xmin": 0,
    "xmax": 4,
    "ymin": -1,
    "ymax": 2,
    "hinge": 12,
    "left_x": 2,
    "right_x": 7,
    "ballast_fit": 1,
    "hinge_x": 0,
}
TWIN = BASE | {"ballast_fit": 0}
CONTROLS = {
    "lighter_ballast": (BASE | {"ballast": 1}, "A"),
    "forward_slide": (BASE | {"seat": 0}, "AC"),
    "higher_y_support": (BASE | {"ymax": 4}, "ABD"),
    "higher_hinge_limit": (BASE | {"hinge": 20}, "ABC"),
    "alternate_ballast_clip": (TWIN, "A"),
}
SOCKETS = ((-2.0, "circle", "ROUND"), (2.0, "square", "SQUARE"))


def seat_plan(plate: Plate, _state: dict[str, int], anchor: Point2) -> None:
    x, y = anchor
    plate.rect((x, y), (7.0, 1.20), METAL, depth=0.20, z=0.37)
    for offset, shape, name in SOCKETS:
        plate.rect((x + offset, y), (1.62, 0.72), DARK, depth=0.16, z=0.45)
        key(plate, (x + offset, y + 1.02), shape, scale=0.8)
        plate.label((x + offset, y - 0.96), name, size=0.30)


def seat_survey(state: dict[str, int]) -> Plate:
    readings = (
        RegisterReading("tray", "CENTERED BARE TRAY MASS"),
        RegisterReading("load", "WORKPIECE MASS"),
        RegisterReading("ballast", "BALLAST MASS"),
        RegisterReading("left_x", "ROUND SEAT X"),
        RegisterReading("right_x", "SQUARE SEAT X"),
        RegisterReading("baly", "BOTH SEATS Y"),
    )
    return register(
        "Tray seat survey and masses",
        readings,
        state,
        {row.key: (-3, 9) for row in readings},
        note="BARE TRAY CENTER AT (0,0)  /  SEATS IN THE SUPPORT DATUM",
        illustration=seat_plan,
    )


def installed_ballast(state: dict[str, int]) -> Plate:
    plate = Plate("Installed underside ballast", 14, 8)
    plate.rect((0, 0), (13.7, 7.7), FLOORS[1], depth=0.18, z=0.16)
    plate.label((0, 3.0), "INSTALLED UNDERSIDE BALLAST", size=0.49)
    plate.rect((0, 0), (11.0, 2.6), METAL, depth=0.22, z=0.34)
    for x, shape, name in SOCKETS:
        plate.rect((x, 0), (2.05, 1.54), DARK, depth=0.20, z=0.51)
        key(plate, (x, 1.87), shape)
        plate.label((x, -2.06), name, size=0.33)

    x, _, _ = SOCKETS[state["ballast_fit"]]
    plate.rect((x, 0), (1.76, 1.31), BRONZE, depth=0.38, z=0.66)
    plate.strip((x - 1.25, 0), (x + 1.25, 0), METAL, width=0.27, z=0.88)
    plate.stud("ballast_fit", (x, 0), STUD, radius=0.16, z=0.99)
    plate.stud("seat_low", (-6.0, 0), ORIGIN, radius=0.12, z=0.43)
    plate.stud("seat_high", (6.0, 0), UNIT, radius=0.12, z=0.43)
    plate.measuring(
        "ballast_fit",
        "ballast_fit",
        "seat_low",
        "seat_high",
        axis="x",
        units=3,
        value=state["ballast_fit"] + 1,
    )
    plate.measurements["ballast_fit"]["start"] = -1
    return plate


def hinge_plan(plate: Plate, state: dict[str, int], anchor: Point2) -> None:
    x, y = anchor
    plate.rect((x, y), (6.9, 2.2), WOOD, depth=0.20, z=0.37)
    plate.strip((x - 3.2, y), (x + 3.2, y), DARK, width=0.05, z=0.48)
    ax = x + 0.60 * state["hinge_x"]
    plate.strip((ax, y - 0.85), (ax, y + 0.85), METAL, width=0.18, z=0.57)
    for offset in (-0.84, 0.84):
        plate.disk((ax, y + offset), 0.20, BRONZE, z=0.62)
    plate.label((x + 1.73, y + 0.50), "+X", size=0.32, z=0.56)
    plate.label((ax - 0.52, y + 0.65), "+Y", size=0.32, z=0.62)
    plate.label((ax + 1.15, y - 0.64), "HINGE LINE", size=0.26, z=0.62)


def hinge_survey(state: dict[str, int]) -> Plate:
    return register(
        "Installed hinge and moment limit",
        (
            RegisterReading("hinge_x", "HINGE LINE X"),
            RegisterReading("hinge", "MAXIMUM WORKPIECE MOMENT"),
        ),
        state,
        {"hinge_x": (-4, 18), "hinge": (-4, 18)},
        note="HINGE PARALLEL TO Y / SAME SUPPORT DATUM",
        illustration=hinge_plan,
    )


def checks(s: dict[str, int], i: str) -> tuple[bool, ...]:
    x = s["rail"] + s[f"{i}x"] if s["seat"] == 0 else s["rail"] - s[f"{i}x"]
    y = s[f"{i}y"]
    ballast_x = s["right_x"] if s["ballast_fit"] else s["left_x"]
    mx = x * s["load"] + s["ballast"] * ballast_x
    my = y * s["load"] + s["ballast"] * s["baly"]
    mass = s["tray"] + s["load"] + s["ballast"]
    return (
        s["xmin"] * mass < mx < s["xmax"] * mass,
        s["ymin"] * mass < my < s["ymax"] * mass,
        abs(x - s["hinge_x"]) * s["load"] < s["hinge"],
    )


def answer(s: dict[str, int]) -> str:
    return "".join(letter for letter in "ABCD" if all(checks(s, letter)))


def geometry() -> Record:
    return {
        "names": list(BASE),
        "worlds": {
            variant: {
                "witness": state,
                "answer": answer(state),
                "plates": [
                    seat_survey(state).record(),
                    *_DATA["base_plates"][:2],
                    hinge_survey(state).record(),
                    _DATA["base_plates"][2],
                    installed_ballast(state).record(),
                ],
            }
            for variant, state in (("base", BASE), ("twin", TWIN))
        },
    }
