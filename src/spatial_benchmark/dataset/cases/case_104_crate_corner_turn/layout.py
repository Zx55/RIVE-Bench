"""Frozen survey geometry for a keyed crate's full quarter-turn."""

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
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import Plate, layout

CASE_ID = "crate_corner_turn"
TITLE = "Indexed crate turns beside a bench"
QUESTION = (
    "At which stations can the crate swing between the two drive stops without "
    "touching the bench? Mount its marked front along the local arrow at each "
    "station. Choose all that apply."
)
OPTIONS = {letter: f"Station {letter}" for letter in "ABCD"}
QUERY = "room_crate_corner_turn"
LETTERS = "abcd"
DIRECTIONS = ((1, 0), (0, 1), (-1, 0), (0, -1))
NAMES = (
    "front",
    "back",
    "left",
    "right",
    *LETTERS,
    "turn",
    *(f"h{k}" for k in LETTERS),
)
BASE = dict(zip(NAMES, (6, -1, 5, -2, -28, -26, -17, -14, 1, 0, 3, 1, 2), strict=True))
TWIN = BASE | {"turn": -1}
CONTROLS = {
    "wider_station_b": (BASE | {"b": -34}, "ABC"),
    "rotate_station_c_reception": (BASE | {"hc": 0}, "A"),
}


def answer(state: dict[str, int]) -> str:
    front, rear, left, right = (abs(state[key]) for key in NAMES[:4])
    corners = ((front, right), (rear, right), (rear, left), (front, left))
    result = []
    for key in LETTERS:
        quadrant = (state[f"h{key}"] - int(state["turn"] < 0)) % 4
        u, v = corners[quadrant]
        if 16 * (u * u + v * v) < state[key] ** 2:
            result.append(key.upper())
    return "".join(result)


def crate(state: dict[str, int]) -> Plate:
    obs = Survey(
        "Crate footprint and its keyed drive pin", (-2.4, 7.2, -2.5, 5.8), theme="slate"
    )
    obs.axis("x", -2, 6)
    obs.axis("y", -2, 5)
    f, b, left, right = (state[key] for key in NAMES[:4])
    obs.rect(
        ((f + b) / 2, (left + right) / 2), (f - b, left - right), WOOD, height=0.24
    )
    obs.rect(
        (f - 0.33, (left + right) / 2),
        (0.39, left - right - 0.45),
        RUST,
        height=0.045,
        foot=0.474,
    )

    for x in (b + 0.37, f - 0.42):
        for y in (right + 0.43, left - 0.43):
            obs.rect((x, y), (0.46, 0.50), STEEL, height=0.08, foot=0.474)
    obs.rect((0, 0), (0.88, 0.57), STEEL, height=0.08, foot=0.48)
    obs.mark("crate_pin", (0, 0), color=BRASS, size=0.15, z=0.59)
    obs.mark("crate_key", (0.36, 0), color=TEAL, size=0.10, z=0.59)
    obs.arrow((0, -1.39), (0, -0.32), IVORY)
    obs.text((0, -1.67), "KEYED PIN", size=0.28, z=0.56)

    for key, at, axis in (
        ("front", (f, 0.70), "x"),
        ("back", (b, 0.40), "x"),
        ("left", (2.25, left), "y"),
        ("right", (1.16, right), "y"),
    ):
        obs.mark(key, at, color=IVORY, z=0.57)
        obs.read(key, key, axis, state[key])
    obs.text((6.47, 1.56), "FRONT", size=0.25)
    obs.text((2.6, -2.36), "FOOTPRINT FROM ABOVE", size=0.25)
    return obs.plate


def stations(state: dict[str, int]) -> Plate:
    room = Survey(
        "Four keyed receivers and the bench face",
        (-8.7, 0.85, -0.5, 9.1),
        theme="linen",
    )
    room.axis("x", -32, 0, values_per_tick=4)
    face = 0.115 / room.scale
    room.wall((face, -0.4), (face, 9), WOOD, thickness=0.23, height=0.58)

    for index, key in enumerate(LETTERS):
        x, y = state[key] / 4, 2.1 * index + 1.1
        u, v = DIRECTIONS[state[f"h{key}"]]
        tip = x + 0.84 * u, y + 0.84 * v
        room.rect((x, y), (1.56, 1.56), STEEL, height=0.19)
        room.mark(key, (x, y), color=BRASS, size=0.14, z=0.52)
        room.mark(
            f"key{key}", (x + 0.35 * u, y + 0.35 * v), color=TEAL, size=0.109, z=0.52
        )
        room.arrow((x + 0.45 * u, y + 0.45 * v), tip, IVORY)
        room.mark(f"head{key}", tip, color=IVORY, size=0.084, z=0.54)
        room.read(key, key, "x", state[key], ticks=4)
        room.text((x - 1.07, y), key.upper(), size=0.37)

    room.text((-0.44, 8.56), "BENCH EDGE", size=0.29)
    room.text((-5.35, 8.55), "STATION SURVEY FROM ABOVE", size=0.32)
    return room.plate


def drive(state: dict[str, int]) -> Plate:
    room = Survey(
        "Working keyed drive from the same overhead side",
        (-3.27, 4.32, -3.1, 3.43),
        theme="clay",
    )
    radius = 2.14
    sign = state["turn"]
    room.plate.disk(room.xy(0, 0), 2.64 * room.scale, STEEL, z=0.31)
    room.plate.disk(room.xy(0, 0), 2.38 * room.scale, (97, 104, 99), z=0.345)
    room.rect((0, 0), (0.92, 0.56), STEEL, height=0.1, foot=0.40)
    room.mark("axis", (0, 0), color=BRASS, size=0.155, z=0.55)
    room.mark("drive_key", (0.37, 0), color=TEAL, size=0.092, z=0.54)

    points = [
        (radius * cos(i * pi / 48), sign * radius * sin(i * pi / 48)) for i in range(25)
    ]
    for first, last in zip(points, points[1:]):
        room.segment(first, last, (43, 53, 55), width=0.42, height=0.39)
        room.segment(first, last, BRASS, width=0.13, height=0.42)
    segment_start = points[12]
    segment_end = points[16]
    room.arrow(segment_start, segment_end, IVORY)
    room.segment((1.57, 0), (2.55, 0), RUST, width=0.18, height=0.48)
    room.segment((0, sign * 1.57), (0, sign * 2.55), RUST, width=0.18, height=0.48)
    room.mark("start", (radius, 0), color=BRASS, size=0.15, z=0.53)
    room.mark("stop", (0, sign * radius), color=IVORY, size=0.15, z=0.53)
    room.text((3.14, 0), "START", size=0.37)
    room.text((0, sign * 2.78), "STOP", size=0.37)
    room.text((-1.2, -sign * 2.8), "WORKING DRIVE", size=0.32)
    return room.plate


def dolly() -> Plate:
    rack = Survey(
        "Unkeyed transport dolly with centered roller",
        (-4, 5, -2.4, 3.1),
        theme="slate",
    )
    rack.rect((0, 0.3), (6.1, 3.5), STEEL, height=0.5)
    rack.rect((0, 0.3), (5.3, 2.7), WOOD, foot=0.75, height=0.16)
    rack.rect((0, 0.3), (0.31, 1.21), RUST, foot=0.91, height=0.15)
    for x in (-3.1, 3.1):
        rack.accent((x, 0.3), RUST)
    return rack.plate


def geometry() -> Record:
    worlds = {"base": BASE, "twin": TWIN}

    def plates(variant: str) -> list[Plate]:
        state = worlds[variant]
        return [crate(state), stations(state), drive(state), dolly()]

    return layout(NAMES, worlds, plates, answer)
