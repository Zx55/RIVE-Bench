"""Indexed bracket tips and a rectangular hatch's continuous quarter-turn."""

from math import cos, pi, sin

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import (
    BRASS,
    INK,
    PAINT,
    Plate,
    layout,
)
from spatial_benchmark.dataset.authoring.survey_exhibit.survey_features import Axis

CASE_ID = "rolling_hatch"
TITLE = "Rolling sluice hatch"
QUESTION = (
    "Which brackets can stay in place while the hatch swings from its rest to the upper "
    "stop without touching their tips? Treat the marked tips as points. Select all that "
    "apply. One or more choices may be correct."
)
OPTIONS = {letter: f"Bracket {letter}" for letter in "ABCD"}
QUERY = "swept_hatch_wedge_clear_of_bracket_tips"
NAMES = (
    "span",
    "radius",
    "direction",
    *(f"{axis}{k}" for axis in "xyz" for k in "ABCD"),
)
BASE = dict(zip(NAMES, (7, 5, 1, 2, 6, 9, 4, 3, 4, 2, -2, 3, 4, 2, 3), strict=True))
TWIN = BASE | {"direction": -1}


def answer(state: dict[str, int]) -> str:
    passing = []
    for letter in "ABCD":
        x, y, z = (state[f"{axis}{letter}"] for axis in "xyz")
        in_axial = 0 <= x <= state["span"]
        toward = state["direction"] * y
        inside = toward >= 0 and z >= 0 and y * y + z * z <= state["radius"] ** 2
        if not (in_axial and inside):
            passing.append(letter)
    return "".join(passing)


CONTROLS = {
    "wider_leaf": (BASE | {"span": 10}, "BD"),
    "farther_tip": (BASE | {"yA": 5}, "ABCD"),
    "higher_tip": (BASE | {"zA": 5}, "ABCD"),
}


def axial(state: dict[str, int]) -> Plate:
    plate = Plate("Wide hinge axle and bracket indices")
    x0, p = -5.95, 1.11
    scale = Axis("axis", "x", x0, -3.75, p, 11)
    scale.draw(plate)
    sx = x0 + state["span"] * p
    plate.rect(
        ((sx + x0) / 2, 2.67), (sx - x0, 0.82), (111, 118, 121), depth=0.26, z=0.23
    )
    plate.strip((x0, 2.67), (sx, 2.67), (195, 183, 145), width=0.12, z=0.38)
    scale.read(plate, "span", state["span"], 2.67, BRASS, z=0.46, radius=0.17)
    for idx, k in enumerate("ABCD"):
        yy = 1.51 - idx * 1.39
        plate.strip((x0, yy), (x0 + 11 * p, yy), (150, 154, 149), width=0.06, z=0.177)
        point = scale.point(state[f"x{k}"], yy)
        plate.rect((point[0], yy), (0.48, 0.63), PAINT[idx], z=0.19)
        scale.read(plate, f"x{k}", state[f"x{k}"], yy, PAINT[idx], z=0.29)
        plate.label((7.12, yy), k, size=0.51)
    plate.label((-3.9, 3.65), "HINGE SPAN", size=0.45)
    return plate


def end_section(state: dict[str, int]) -> Plate:
    plate = Plate("Hinge cross section and quarter-stop guide")
    sx, sy, p = -0.31, -3.07, 0.92
    scale = Axis("r", "x", sx, -3.61, p, 6)
    scale.draw(plate)
    orient = state["direction"]
    extent = state["radius"] * p
    plate.rect(
        (sx + orient * extent / 2, sy),
        (extent + 0.12, 0.38),
        (170, 113, 72),
        depth=0.24,
        z=0.20,
    )
    plate.stud("hinge", (sx, sy), INK, z=0.34, radius=0.22)
    for i in range(12):
        phi0 = i * pi / 24
        phi1 = (i + 1) * pi / 24
        r = extent * 0.84
        a, b = ((sx + orient * r * cos(t), sy + r * sin(t)) for t in (phi0, phi1))
        plate.strip(a, b, (194, 117, 51), width=0.089, z=0.239 + i * 0.0005)
    plate.rect(
        (sx, sy + extent / 2), (0.18, extent), (105, 119, 126), depth=0.18, z=0.21
    )
    plate.label((sx, sy + extent + 0.35), "UPPER STOP", size=0.38)
    scale.read(plate, "direction", orient, sy, PAINT[1], z=0.35, radius=0.125)
    scale.read(plate, "radius", state["radius"], -2.23, BRASS, z=0.34, radius=0.145)
    plate.strip((sx, -2.24), (sx + extent, -2.24), (122, 132, 129), width=0.07, z=0.22)
    plate.label((sx + 2.2, -1.82), "LEAF GAUGE", size=0.33)
    return plate


def brackets(state: dict[str, int], field: str) -> Plate:
    plate = Plate(
        "Indexed tip heights" if field == "z" else "Signed tip depth relative to hinge"
    )
    start, p = (-2.94, 0.88) if field == "z" else (-0.41, 0.89)
    n = 7 if field == "z" else 4
    for idx, k in enumerate("ABCD"):
        x = -5.52 + 3.66 * idx
        scale = Axis(k, "y", start, x - 0.68, p, n)
        scale.draw(plate)
        plate.rect((x, 0), (2.54, 6.83), (132, 145, 146), depth=0.16, z=0.14)
        # Gauge marks stand proud of the rack face.
        v = state[f"{field}{k}"]
        yy = start + v * p
        plate.rect((x + 0.59, yy), (1.12, 0.36), PAINT[idx], depth=0.16, z=0.21)
        scale.read(plate, f"{field}{k}", v, x + 0.33, PAINT[idx], z=0.34, radius=0.15)
        plate.label((x, -3.88), k, size=0.52)
    return plate


def old_hatch() -> Plate:
    plate = Plate("Unfitted reserve hatch")
    plate.rect((0, 0), (6.29, 3.64), (111, 127, 136), depth=0.19, z=0.19)
    for x in (-2.45, 2.45):
        plate.rect((x, 2.1), (0.53, 0.88), BRASS, depth=0.19, z=0.23)
    plate.label((0, -2.83), "UNFITTED RESERVE", size=0.49)
    return plate


def geometry() -> Record:
    worlds = {"base": BASE, "twin": TWIN}

    def plates(v: str) -> list[Plate]:
        state = worlds[v]
        return [
            axial(state),
            end_section(state),
            brackets(state, "y"),
            brackets(state, "z"),
            old_hatch(),
        ]

    return layout(NAMES, worlds, plates, answer)
