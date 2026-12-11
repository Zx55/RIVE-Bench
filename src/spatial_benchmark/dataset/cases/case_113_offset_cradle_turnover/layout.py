"""Keyed two-axis cradle with surveyed stationary sockets."""

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import (
    BRASS,
    Plate,
    layout,
)
from spatial_benchmark.dataset.authoring.workshop_fixture.marking import (
    BLACK,
    BLUE,
    COLORS,
    IRON,
    RED,
    TEAL,
    VIOLET,
    arrow,
    grid,
    mark,
    offcut,
    rail,
    tag,
)

CASE_ID = "offset_cradle_turnover"
TITLE = "Indexed cradle turn-over"
QUERY = "successive_fixed_axis_pin_socket_alignment"
QUESTION = (
    "Turn the cradle to its two stops, sliding it between the turns as shown. "
    "Which sockets does a pin tip reach in the locked position? Select all that apply."
)
OPTIONS = {letter: f"Socket {letter}" for letter in "ABCD"}

NAMES = (
    "rx",
    "ry",
    "rz",
    "tx",
    "ty",
    "tz",
    "yaw",
    "roll",
    "shift",
    "oy",
    "oz",
    *(f"{letter}{axis}" for letter in "ABCD" for axis in "xyz"),
)
BASE = dict(
    zip(
        NAMES,
        (2, 3, 3, -1, 4, 2, 1, 0, 5, 2, 1, 2, 4, 2, 2, 2, 1, 1, 3, 4, 1, 4, 3),
        strict=True,
    )
)
TWIN = BASE | {"rz": 1, "tz": 1}
CONTROLS = {
    "lower_initial_tips": (TWIN, "B"),
    "lower_a_socket": (BASE | {"Az": 1}, "AC"),
}


def answer(s: dict[str, int]) -> str:
    yaw, roll = (2 * s[key] - 1 for key in ("yaw", "roll"))
    pins = [
        (
            s["shift"] - yaw * s[key + "y"],
            s["oy"] - roll * (s[key + "z"] - s["oz"]),
            s["oz"] + roll * (yaw * s[key + "x"] - s["oy"]),
        )
        for key in "rt"
    ]
    return "".join(
        letter for letter in "ABCD" if tuple(s[letter + axis] for axis in "xyz") in pins
    )


def original_plan(s: dict[str, int]) -> Plate:
    plate = Plate("Cradle face in its initial lock", 14, 8)
    axes = grid(plate, "deck", (-1.5, -2.7), 4, 5, 0.97, left=2)
    plate.rect((-4.80, -0.30), (0.75, 5.8), IRON, depth=0.35, z=0.21)
    plate.rect((3.45, -0.30), (0.75, 5.8), IRON, depth=0.35, z=0.21)
    for key, paint in (("r", RED), ("t", TEAL)):
        mark(
            plate,
            key,
            axes,
            (s[key + "x"], s[key + "y"]),
            paint,
            keys=(key + "x", key + "y"),
        )
    arrow(plate, (-1.5, -3.03), (2.70, -3.03), BLUE)
    arrow(plate, (-3.8, -2.7), (-3.8, 2.0), BLUE)
    plate.disk((-1.5, -2.7), 0.22, BRASS, z=0.32)
    tag(plate, (2.9, -3.1), "X")
    tag(plate, (-3.95, 2.45), "Y")
    tag(plate, (0.35, 3.3), "CRADLE / PLAN", size=0.48)
    return plate


def original_elevation(s: dict[str, int]) -> Plate:
    plate = Plate("Initial height above the single brass datum", 14, 8)
    axes = grid(plate, "height", (-2.8, -2.6), 5, 5, 0.97)
    for key, col, y in (("r", RED, 1), ("t", TEAL, 4)):
        x = axes[0].point(y)[0]
        top = axes[1].point(s[key + "z"])[1]
        plate.rect((x, (top - 2.6) / 2), (0.25, top + 2.6), col, depth=0.30, z=0.25)
        mark(plate, key, axes, (y, s[key + "z"]), col)
        axes[1].read(plate, key + "z", s[key + "z"], x, col, marker=key)
    plate.strip((-3.2, -2.60), (2.8, -2.60), BRASS, width=0.10, z=0.319)
    arrow(plate, (-3.55, -2.5), (-3.55, 2.25), BLUE)
    tag(plate, (-3.58, 2.58), "Z")
    tag(plate, (-0.05, 3.25), "CRADLE / ELEVATION", size=0.48)
    return plate


def stops(s: dict[str, int]) -> Plate:
    plate = Plate("Indexed first turn, carriage detent and terminal roll stop", 15, 9)
    rails = (
        ("yaw", s["yaw"], "1   TURN ABOUT Z", 3.1),
        ("shift", s["shift"], "2   SLIDE ALONG +X", 1.62),
        ("roll", s["roll"], "3   TURN ABOUT X", 0.14),
        ("oy", s["oy"], "ROLL AXIS Y", -1.34),
        ("oz", s["oz"], "ROLL AXIS Z", -2.82),
    )
    for field, value, label, y in rails:
        rail(
            plate,
            field,
            y,
            ((field, value, COLORS[0]),),
            label=label,
            start=-1.3,
            pitch=0.9,
            count=5,
        )
        if field in {"yaw", "roll"}:
            tag(plate, (-1.52, y - 0.67), "−90°")
            tag(plate, (-0.26, y - 0.67), "+90°")
    return plate


def sockets(s: dict[str, int]) -> Plate:
    plate = Plate("Four bored motionless sockets", 16, 11)
    for j, letter in enumerate("ABCD"):
        x, y = -5.8 + 7.3 * (j % 2), -4.2 + 5.15 * (1 - j // 2)
        color = VIOLET
        ax, ay = grid(plate, letter, (x, y), 3, 4, 0.77)
        sx, sy, sz = (s[letter + a] for a in "xyz")
        loc = (ax.point(sx)[0], ay.point(sy)[1])
        plate.disk(loc, 0.29, BLACK, z=0.295)
        mark(
            plate,
            letter,
            (ax, ay),
            (sx, sy),
            color,
            keys=(letter + "x", letter + "y"),
            radius=0.12,
        )
        side_x = x + 3.1
        _, depth = grid(plate, letter + "stop", (side_x, y), 2, 4, 0.77, back=IRON)
        plate.rect((side_x + 0.77, y + 1.54), (0.36, 3.16), BLACK, depth=0.2, z=0.28)
        depth.read(plate, letter + "z", sz, side_x + 0.77, color, z=0.44)
        tag(plate, (x + 0.8, y + 3.55), letter + "  PLAN", size=0.41)
        tag(plate, (side_x + 0.7, y + 3.55), "Z STOP", size=0.32)
    return plate


def geometry() -> Record:
    worlds = {"base": BASE, "twin": TWIN}
    return layout(
        NAMES,
        worlds,
        lambda v: [
            original_plan(worlds[v]),
            original_elevation(worlds[v]),
            stops(worlds[v]),
            sockets(worlds[v]),
            offcut("Circular locating collar at the next work station", "shaft"),
        ],
        answer,
    )
