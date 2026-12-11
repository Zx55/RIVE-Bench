"""Quarter-turn carrier, fixed stop positions, and recessed landing pockets."""

from math import cos, pi, sin

from spatial_benchmark.dataset.authoring.mechanical_register import (
    BRONZE,
    DARK,
    METAL,
    STUD,
    direction,
    foil,
    gear_face,
    key,
)
from spatial_benchmark.dataset.authoring.room_survey import STEEL, WOOD, Survey
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.workshop_fixture.marking import arrow
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import (
    CREAM,
    INK,
    ORIGIN,
    UNIT,
    Plate,
    Point2,
    layout,
)

CASE_ID = "keyed_rotary_carrier"
TITLE = "Keyed quarter-turn carrier and landing pockets"
QUESTION = (
    "In which bays can the carrier make its quarter turn without hitting a stop, "
    "then lower into both pockets? Select all that apply."
)
OPTIONS = {letter: f"Bay {letter}" for letter in "ABCD"}
FIELDS = (
    "openBelt",
    "east",
    "west",
    *(axis + c for c in "ABCD" for axis in "xy"),
    *(side + c for c in "ABCD" for side in "ns"),
)
BASE = {
    "openBelt": 0,
    "east": 6,
    "west": -3,
    "xA": 3,
    "yA": -4,
    "xB": -3,
    "yB": 4,
    "xC": -3,
    "yC": -4,
    "xD": 4,
    "yD": -3,
    "nA": 5,
    "sA": -8,
    "nB": 5,
    "sB": -8,
    "nC": 8,
    "sC": -5,
    "nD": 8,
    "sD": -8,
}
TWIN = BASE | {"openBelt": 1}
CONTROLS = {
    "omit_view_1": (TWIN, "CD"),
    "omit_view_2": (BASE | {"east": 4}, "ABCD"),
    "omit_view_3": (BASE | {"xA": -3}, "AB"),
    "omit_view_4": (BASE | {"sC": -8}, "BC"),
}


def reaches(state: dict[str, int], letter: str) -> bool:
    """Evaluate both directed swept sectors and then the lowering fit."""
    east, west = state["east"], -state["west"]
    x, y = (state[axis + letter] for axis in "xy")
    ccw = bool(state["openBelt"])
    east_side_y = y if ccw else -y
    squared_radius = x * x + y * y
    hits_east = x >= 0 and east_side_y >= 0 and squared_radius <= east * east
    hits_west = x <= 0 and east_side_y <= 0 and squared_radius <= west * west
    north, south = (state[side + letter] for side in "ns")
    north_finger, south_finger = (east, west) if ccw else (west, east)
    return (
        not (hits_east or hits_west) and north_finger < north and south_finger < -south
    )


def answer(state: dict[str, int]) -> str:
    return "".join(letter for letter in "ABCD" if reaches(state, letter))


def belt_view(state: dict[str, int]) -> Plate:
    """Trace the marked drive strand to its actual driven pulley tangent."""
    plate = Plate("Fitted transmission from the workshop north side", 15, 9)
    plate.rect((0, 0), (14.6, 8.6), (165, 159, 142), depth=0.18, z=0.15)
    plate.rect((0, -0.15), (11.75, 4.25), DARK, depth=0.28, z=0.41)
    plate.label((0, 3.62), "FITTED BELT / SAME OVERHEAD FRAME", size=0.50)
    plate.label((-3.46, -2.70), "MOTOR", size=0.40)
    plate.label((3.44, -2.70), "CARRIER SHAFT", size=0.40)
    gear_face(plate, (-3.3, 0), 1.37, 18)
    gear_face(plate, (3.3, 0), 1.37, 18)
    plate.rect((3.3, -0.21), (0.62, 0.14), METAL, depth=0.07, z=0.78)
    for x in (3.06, 3.54):
        plate.rect((x, 0.03), (0.14, 0.58), METAL, depth=0.07, z=0.78)
    open_belt = state["openBelt"]
    y = 1.19 if open_belt else -1.19
    left_x, right_x = (-3.30, 3.30) if open_belt else (-2.94, 2.94)
    plate.strip((left_x, -1.19), (right_x, -y), (37, 125, 115), width=0.28, z=0.71)
    plate.strip((left_x, 1.19), (right_x, y), (46, 181, 156), width=0.28, z=0.76)
    plate.stud("belt_point", (right_x - 0.02, y), STUD, radius=0.104, z=0.86)
    plate.stud("belt_low", (5.24, -1.19), ORIGIN, radius=0.10, z=0.85)
    plate.stud("belt_high", (5.24, 1.19), UNIT, radius=0.10, z=0.85)
    plate.measuring(
        "openBelt",
        "belt_point",
        "belt_low",
        "belt_high",
        axis="y",
        units=1,
        value=open_belt,
    )

    # A circular engraved arrow shows the motor's CCW rotation in this frame.
    arc = [
        (-3.3 + 1.75 * cos(a), 1.75 * sin(a))
        for a in (0.25 * pi + 0.56 * pi * i / 12 for i in range(13))
    ]
    for p, q in zip(arc, arc[1:]):
        plate.strip(p, q, CREAM, width=0.09, z=0.88)
    arrow(plate, arc[-3], arc[-1], CREAM, width=0.095, z=0.94)
    plate.label((-3.3, 2.38), "MOTOR INPUT / CCW", color=INK, size=0.32)
    direction(plate, (6.15, 2.42), (6.15, 3.08))
    plate.label((6.15, 3.34), "N", size=0.27)
    plate.label((0, -3.38), "TOP VIEW / SAME NORTH KEY AS BAYS", size=0.31)
    return plate


def carrier_view(state: dict[str, int]) -> Plate:
    """Show the asymmetric carrier in its indexed starting phase."""
    survey = Survey(
        "Keyed carrier home position", (-8.8, 8.8, -4.0, 4.5), theme="linen"
    )
    survey.axis("x", -8, 8)
    plate = survey.plate
    for loc in (-8, 0, 8):
        survey.text((loc, -3.85), str(loc), size=0.33, z=0.46)
    plate.rect((0, 0.15), (12.4, 2.36), DARK, depth=0.22, z=0.42)
    # The rail's ends are surveyed from the shaft center, not from the widest part of the housing.
    for field, name in (("west", "left_tip"), ("east", "right_tip")):
        tip = state[field]
        start, end = survey.xy(0, 0), survey.xy(tip, 0)
        plate.strip(start, end, BRONZE, width=0.22, z=0.71)
        survey.mark(name, (tip, 0), color=STUD, size=0.11, z=0.84)
        survey.read(field, name, "x", tip)
        survey.segment((tip, -0.40), (tip, -3.42), CREAM, width=0.052, height=0.55)
    gear_face(plate, survey.xy(0, 0), 0.69, 14)
    key(plate, survey.xy(0, 0), "fork", scale=0.83)
    survey.text((0, 3.45), "FORK KEY HOME POSITION", size=0.47, z=0.47)
    survey.text((0, -1.25), "SHAFT CENTRE / REFERENCE ZERO", size=0.29, z=0.58)
    survey.arrow((6.65, 2.05), (6.65, 3.07), INK)
    survey.text((6.65, 3.43), "N", size=0.27)
    for loc in ((-5.9, 2.1), (-6.8, 1.75), (5.3, 2.33)):
        w = survey.xy(*loc)
        plate.rect(w, (0.61, 0.23), WOOD, depth=0.36, z=0.43)
    return plate


def bay_centers() -> tuple[Point2, ...]:
    return ((-4.20, 3.1), (4.78, 3.1), (-4.20, -3.7), (4.78, -3.7))


def stop_view(state: dict[str, int]) -> Plate:
    """Read each circular stop centre in the common keyed north frame."""
    plate = Plate("Upper-plane stop survey", 20.5, 15.9)
    plate.rect((0, 0), (20.0, 15.4), (166, 156, 139), depth=0.16, z=0.15)
    plate.label((0, 7.19), "BAY STOPS / ROTATION HEIGHT", size=0.53)
    direction(plate, (8.69, 6.31), (8.69, 7.18))
    plate.label((8.69, 7.50), "N", size=0.28)
    scale = 0.46

    for letter, (cx, cy) in zip("ABCD", bay_centers(), strict=True):
        plate.rect((cx, cy), (7.2, 5.84), STEEL, depth=0.23, z=0.34)
        plate.label((cx + 2.94, cy + 2.30), letter, size=0.47, color=CREAM, z=0.48)
        plate.disk((cx, cy), 0.33, DARK, z=0.56)
        key(plate, (cx, cy), "fork", scale=0.66)

        for axis in "xy":
            origin = cx, cy
            x_axis = axis == "x"
            start = (
                (cx - 5 * scale, cy - 2.55) if x_axis else (cx - 2.65, cy - 5 * scale)
            )
            end = (cx + 5 * scale, cy - 2.55) if x_axis else (cx - 2.65, cy + 5 * scale)
            plate.strip(start, end, DARK, width=0.029, z=0.49)
            stepx, stepy = (scale, 0) if x_axis else (0, scale)
            for tick in range(-5, 6):
                point = start[0] + stepx * (tick + 5), start[1] + stepy * (tick + 5)
                w, h = (
                    (0.028, 0.21 if tick == 0 else 0.14)
                    if x_axis
                    else (0.21 if tick == 0 else 0.14, 0.028)
                )
                plate.rect(point, (w, h), CREAM, depth=0.022, z=0.56)
            for suffix, point, color, reading in (
                ("low", start, ORIGIN, "-5"),
                ("high", end, UNIT, "5"),
            ):
                plate.stud(
                    f"{letter}_{axis}_{suffix}", point, color, radius=0.115, z=0.71
                )
                tx, ty = (
                    (point[0], point[1] - 0.24)
                    if x_axis
                    else (point[0] - 0.26, point[1])
                )
                plate.label((tx, ty), reading, color=CREAM, size=0.18, z=0.68)

            plate.strip(
                (
                    origin[0] - (2.47 if x_axis else 0),
                    origin[1] - (0 if x_axis else 2.43),
                ),
                (
                    origin[0] + (2.47 if x_axis else 0),
                    origin[1] + (0 if x_axis else 2.43),
                ),
                (102, 146, 148),
                width=0.028,
                z=0.49,
            )

        x, y = state["x" + letter], state["y" + letter]
        stop = cx + x * scale, cy + y * scale
        plate.disk(stop, 0.11, BRONZE, z=0.74)
        plate.stud("stop" + letter, stop, STUD, radius=0.088, z=0.97)
        for axis, value in (("x", x), ("y", y)):
            name = axis + letter
            plate.measuring(
                name,
                "stop" + letter,
                f"{letter}_{axis}_low",
                f"{letter}_{axis}_high",
                axis=axis,
                units=10,
                value=value + 5,
            )
            plate.measurements[name]["start"] = -5

    return plate


def seat_view(state: dict[str, int]) -> Plate:
    """Measure retracted pocket ends along the north-south axis below sweep height."""
    plate = Plate("Below-deck landing pockets", 17.2, 12.5)
    plate.rect((0, 0), (16.8, 12.1), (166, 159, 143), depth=0.18, z=0.14)
    plate.label((0, 5.41), "LANDING POCKETS / BELOW TURN PLANE", size=0.49)
    direction(plate, (7.78, 4.27), (7.78, 4.92))
    plate.label((7.78, 5.20), "N", size=0.26)
    scale = 0.40
    for letter, cx in zip("ABCD", (-5.65, -1.90, 1.85, 5.6), strict=True):
        plate.rect((cx, 0), (2.75, 8.65), DARK, depth=0.12, z=0.30)
        for dx in (-0.82, 0.82):
            plate.rect((cx + dx, 0), (1.11, 8.65), METAL, depth=0.22, z=0.44)
        plate.label((cx, -4.81), letter, size=0.43, z=0.48)
        low, high = (cx - 0.83, -3.6), (cx - 0.83, 3.6)
        plate.strip(low, high, CREAM, width=0.045, z=0.53)
        for tick in range(-9, 10):
            plate.rect(
                (low[0], tick * scale),
                (0.21 if tick == 0 else 0.13, 0.025),
                CREAM,
                depth=0.03,
                z=0.56,
            )
        plate.stud(letter + "low", low, ORIGIN, radius=0.078, z=0.74)
        plate.stud(letter + "high", high, UNIT, radius=0.078, z=0.74)
        for value in (-9, 0, 9):
            plate.label(
                (cx - 1.12, value * scale), str(value), color=CREAM, size=0.21, z=0.66
            )
        key(plate, (cx, 0), "fork", scale=0.76)

        for side, sign in (("n", 1), ("s", -1)):
            field = side + letter
            end = state[field]
            far, edge = end * scale, 4.325 * sign
            plate.rect(
                (cx, (far + edge) / 2),
                (0.54, abs(far - edge)),
                METAL,
                depth=0.22,
                z=0.44,
            )
            plate.stud(field, (cx, far), STUD, radius=0.093, z=0.65)
            plate.measuring(
                field,
                field,
                letter + "low",
                letter + "high",
                axis="y",
                units=18,
                value=9 + end,
            )
            plate.measurements[field]["start"] = -9

    return plate


def observations(state: dict[str, int]) -> list[Plate]:
    return [
        belt_view(state),
        carrier_view(state),
        stop_view(state),
        seat_view(state),
        foil(
            "Spare calibration yoke",
            identity="SQUARE KEY / HAND TURN JIG",
            shape="square",
            span=8.6,
            offsets=(-2.8, 1.7, 3.2),
            theme=1,
        ),
    ]


def geometry() -> Record:
    worlds = {"base": BASE, "twin": TWIN}
    return layout(FIELDS, worlds, lambda variant: observations(worlds[variant]), answer)
