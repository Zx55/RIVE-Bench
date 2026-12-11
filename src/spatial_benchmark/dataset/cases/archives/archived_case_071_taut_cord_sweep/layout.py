"""A rising and falling guide pair set the sweep of one taut exposed cord."""

from math import cos, pi, sin

from spatial_benchmark.dataset.authoring.room_survey import (
    BRASS,
    IVORY,
    RUST,
    STEEL,
    TEAL,
    WOOD,
    Survey,
)
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import (
    PAINT,
    Plate,
    layout,
)

CASE_ID = "taut_cord_sweep"
TITLE = "Two-carriage taut cord sweep"
QUERY = "guided_cord_forbidden_mark_crossing"
QUESTION = (
    "Move the brass carriage from START to STOP. The spring reel keeps the exposed "
    "cord taut. Which marked points does that cord pass directly over during the "
    "move? Choose all that apply."
)
OPTIONS = {letter: f"Mark {letter}" for letter in "ABCD"}
NAMES = (
    "start_x",
    "start_y",
    "stop_x",
    "return",
    *(k + c for k in "abcd" for c in "xy"),
)
BASE = dict(zip(NAMES, (2, 10, 10, 1, 2, 2, 4, 3, 1, 10, 3, 4), strict=True))
TWIN = BASE | {"start_y": 14}
CONTROLS = {"closer_b": (BASE | {"by": 1}, "AB")}


def reached(length: int, lower: int, upper: int, x: int, y: int) -> bool:
    q = length + x - y
    lo = (length - lower) * (lower - x) - y * lower
    hi = (length - upper) * (upper - x) - y * upper
    has_nonnegative = (
        q * q >= 4 * length * x if 2 * lower <= q <= 2 * upper else max(lo, hi) >= 0
    )
    return min(lo, hi) <= 0 and has_nonnegative


def answer(state: dict[str, int]) -> str:
    lower, upper = state["start_x"], state["stop_x"]
    length = lower + state["start_y"]
    if state["return"] != 1:
        raise ValueError("The two sliders must share the shown fixed return path.")
    return "".join(
        key.upper()
        for key in "abcd"
        if reached(length, lower, upper, state[key + "x"], state[key + "y"])
    )


def corner_key(obs: Survey) -> None:
    obs.rect((0, 0), (0.72, 0.74), STEEL, height=0.14, foot=0.28)
    obs.segment((0.34, 0), (0, 0), TEAL, width=0.13, height=0.43)
    obs.segment((0, 0), (0, 0.52), TEAL, width=0.13, height=0.43)
    obs.accent((-0.16, 0.21), RUST, radius=0.085)


def spring_reel(obs: Survey, x: float, y: float) -> None:
    """A separate take-up drum keeps the changing exposed diagonal taut."""
    obs.plate.disk(obs.xy(x, y), 0.46, STEEL, z=0.46)
    obs.plate.disk(obs.xy(x, y), 0.35, WOOD, z=0.50)
    moves = []
    for i in range(29):
        angle = 5 * pi * i / 28
        r = 0.027 + 0.075 * i / 28
        moves.append((x + r * cos(angle), y + r * sin(angle)))
    for a, b in zip(moves, moves[1:]):
        obs.segment(a, b, BRASS, width=0.043, height=0.58)
    obs.rect((x, y - 0.29), (0.50, 0.37), RUST, height=0.15, foot=0.38)


def drive_photo() -> Plate:
    obs = Survey(
        "Cutaway of the guide coupling and separate cord reel",
        (-1.22, 7.7, -1.31, 7.7),
        theme="slate",
    )
    guide_end = 6
    for a, b in [((0, 0), (guide_end, 0)), ((0, 0), (0, guide_end))]:
        obs.segment(a, b, STEEL, width=0.48, height=0.32)
    obs.segment((guide_end, 0), (0, 0), RUST, width=0.09, height=0.44)
    obs.segment((0, 0), (0, guide_end), RUST, width=0.09, height=0.44)
    obs.plate.disk(obs.xy(0, 0), 0.34, STEEL, z=0.44)
    obs.mark("return_corner", (0, 0), color=RUST, size=0.133, z=0.48)
    obs.mark("return_x", (guide_end * 0.57, 0), color=RUST, size=0.10, z=0.49)
    obs.mark("return_y", (0, guide_end * 0.53), color=RUST, size=0.10, z=0.49)
    obs.rect((0, guide_end), (0.62, 0.57), TEAL, height=0.24, foot=0.34)
    obs.mark("jade", (0, guide_end), color=TEAL, size=0.128, z=0.62)
    obs.rect((guide_end, 0), (0.71, 0.68), BRASS, height=0.23, foot=0.39)
    spring_reel(obs, guide_end, 0)
    obs.mark("reel", (guide_end, 0), color=BRASS, size=0.104, z=0.60)
    obs.segment((guide_end, 0), (0, guide_end), IVORY, width=0.095, height=0.58)
    obs.text((6.36, 0.89), "SPRING REEL", size=0.31)
    obs.text((3.82, -0.66), "FIXED-LENGTH RETURN", size=0.30)
    obs.text((4.60, 3.44), "EXPOSED CORD", size=0.30)
    return obs.plate


def travel(state: dict[str, int]) -> Plate:
    obs = Survey(
        "Mounted assembly with start and stop indexes",
        (-1.65, 11.4, -1.05, 15.4),
        theme="clay",
    )
    obs.axis("x", 0, 10)
    obs.axis("y", 0, 14)
    corner_key(obs)
    start_x, start_y, stop_x = (state[k] for k in ("start_x", "start_y", "stop_x"))
    for a, b in [((0, 0), (10, 0)), ((0, 0), (0, 14))]:
        obs.segment(a, b, STEEL, width=0.19, height=0.36)
    obs.segment((start_x, 0), (0, start_y), IVORY, width=0.054, height=0.46)
    obs.rect((start_x, 0), (0.86, 1.03), BRASS, height=0.26, foot=0.36)
    obs.rect((0, start_y), (0.92, 0.91), TEAL, height=0.20, foot=0.36)
    obs.rect((stop_x, 0), (0.48, 1.33), RUST, height=0.23, foot=0.34)
    obs.mark(
        "start_x",
        (start_x, 0),
        color=BRASS,
        size=0.141,
        z=0.66,
        label="START",
        label_offset=(0.48, 0.48),
    )
    obs.mark(
        "start_y",
        (0, start_y),
        color=TEAL,
        size=0.141,
        z=0.61,
        label="FOLLOWER",
        label_offset=(0.73, 0.56),
    )
    obs.mark(
        "stop_x",
        (stop_x, 0),
        color=RUST,
        size=0.138,
        z=0.63,
        label="STOP",
        label_offset=(-0.56, 0.56),
    )
    for key, axis in (("start_x", "x"), ("start_y", "y"), ("stop_x", "x")):
        obs.read(key, key, axis, state[key])
    return obs.plate


def board(state: dict[str, int]) -> Plate:
    obs = Survey(
        "Floor witness marks on the registered board under the guides",
        (-1.12, 6.25, -1.02, 11.12),
        theme="linen",
    )
    obs.axis("x", 0, 6)
    obs.axis("y", 0, 11)
    obs.rect((2.98, 5.21), (6.04, 10.48), (205, 193, 166), height=0.037)
    for x in range(7):
        obs.segment((x, 0), (x, 10.4), (164, 154, 133), width=0.019, height=0.275)
    for y in range(11):
        obs.segment((0, y), (6, y), (164, 154, 133), width=0.019, height=0.275)
    corner_key(obs)
    for key, color in zip("abcd", PAINT):
        point = (state[key + "x"], state[key + "y"])
        obs.mark(key, point, color=color, size=0.129, z=0.32, label=key.upper())
        for axis in "xy":
            obs.read(key + axis, key, axis, state[key + axis])
    return obs.plate


def spare() -> Plate:
    obs = Survey(
        "Unused spare cords and a reel on the service bench",
        (-3.1, 3.91, -2.4, 2.4),
        theme="limestone",
    )
    obs.rect((0, 0), (4.6, 3.2), WOOD, height=0.32, foot=0.30)
    for x, pigment in (-1.25, RUST), (0.48, STEEL), (1.6, TEAL):
        obs.plate.disk(obs.xy(x, 0), 0.63, pigment, z=0.674)
        obs.plate.disk(obs.xy(x, 0), 0.40, IVORY, z=0.708)
        obs.plate.disk(obs.xy(x, 0), 0.16, pigment, z=0.745)
    obs.text((0, 1.87), "DISCONNECTED SPARES", size=0.33)
    return obs.plate


def geometry() -> Record:
    worlds = {"base": BASE, "twin": TWIN}

    def plates(variant: str) -> list[Plate]:
        state = worlds[variant]
        return [drive_photo(), travel(state), board(state), spare()]

    return layout(NAMES, worlds, plates, answer)
