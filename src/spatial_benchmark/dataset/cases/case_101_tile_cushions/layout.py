"""Planar bounce stations, finite cushion rails and first-return bays."""

from fractions import Fraction

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import (
    BRASS,
    CREAM,
    INK,
    PAINT,
    Plate,
    layout,
)
from spatial_benchmark.dataset.authoring.survey_exhibit.survey_features import Axis

CASE_ID = "tile_cushions"
TITLE = "Two-cushion return court"
QUESTION = (
    "Which guide settings send the test ball into an open bay on its first return to the "
    "entrance edge after bouncing from both wooden cushions? Treat the ball as a point "
    "and each bounce as a straight-line reflection. Two return-rail ticks equal one "
    "court-grid unit. Select all that apply. One or more "
    "choices may be correct."
)
OPTIONS = {letter: f"Setting {letter}" for letter in "ABCD"}
QUERY = "two_specular_bounces_at_finite_edges"
NAMES = (
    "width",
    "height",
    "low1",
    "high1",
    "low2",
    "high2",
    *(f"{p}{letter}" for p in ("start", "rise", "run") for letter in "ABCD"),
)
BASE = dict(
    zip(NAMES, (8, 8, 5, 7, 11, 13, 3, 2, 1, 3, 2, 2, 3, 1, 4, 4, 4, 4), strict=True)
)
TWIN = BASE | {"low1": 3, "high1": 5, "low2": 9, "high2": 11}


def passed(state: dict[str, int], letter: str) -> bool:
    x, y = state["width"], state["height"]
    a = state[f"start{letter}"]
    slope = Fraction(state[f"rise{letter}"], state[f"run{letter}"])
    at_right = a + slope * x
    virtual = a + slope * 2 * x
    two = a < y and at_right < y < virtual < 2 * y
    back = 2 * y - virtual
    return two and any(
        state[f"low{i}"] < 2 * back < state[f"high{i}"] for i in range(1, 3)
    )


def answer(state: dict[str, int]) -> str:
    return "".join(letter for letter in "ABCD" if passed(state, letter))


CONTROLS = {"changed_guide": (BASE | {"riseB": 1}, "C")}


def court(state: dict[str, int]) -> Plate:
    plate = Plate("Cushioned entrance court")
    x0, y0, p = -4.69, -3.11, 0.72
    w, h = state["width"], state["height"]
    xs, ys = x0 + w * p, y0 + h * p
    ax = Axis("xc", "x", x0, y0 - 0.48, p, 9)
    ay = Axis("yc", "y", y0, x0 - 0.51, p, 9)
    ax.draw(plate)
    ay.draw(plate)
    plate.rect(
        ((x0 + xs) / 2, (y0 + ys) / 2),
        (xs - x0, ys - y0),
        (152, 160, 158),
        depth=0.17,
        z=0.17,
    )
    for i in range(w + 1):
        x = x0 + p * i
        plate.strip((x, y0), (x, ys), (104, 111, 109), width=0.036, z=0.276)
    for i in range(h + 1):
        y = y0 + p * i
        plate.strip((x0, y), (xs, y), (104, 111, 109), width=0.036, z=0.272)
    for xx, yy, size in (
        (xs, (ys + y0) / 2, (0.36, ys - y0)),
        ((x0 + xs) / 2, ys, (xs - x0, 0.36)),
    ):
        plate.rect((xx, yy), size, (133, 84, 50), depth=0.26, z=0.27)
    ax.read(plate, "width", w, y0, BRASS, z=0.43)
    ay.read(plate, "height", h, x0, BRASS, z=0.43)
    plate.label((3.91, 0.34), "MOUTH AT", size=0.34)
    plate.label((3.91, -0.22), "WHITE EDGE", size=0.34)
    plate.strip((x0, y0), (x0, ys), CREAM, width=0.12, z=0.29)
    return plate


def guide(state: dict[str, int]) -> Plate:
    plate = Plate("Four keyed driving guides")
    for idx, letter in enumerate("ABCD"):
        x0 = -5.84 + 7.36 * (idx % 2)
        y0 = 0.64 - 4.03 * (idx // 2)
        p = 0.70
        w, h = state[f"run{letter}"], state[f"rise{letter}"]
        ax = Axis(f"x{letter}", "x", x0, y0 - 0.36, p, 5)
        ay = Axis(f"y{letter}", "y", y0, x0 - 0.41, p, 4)
        ax.draw(plate, z=0.32)
        ay.draw(plate, z=0.32)
        plate.rect((x0 + 1.53, y0 + 1.17), (4.29, 3.12), (144, 151, 149), z=0.17)
        for i in range(6):
            xx = x0 + i * p
            plate.strip(
                (xx, y0), (xx, y0 + 4 * p), (109, 116, 112), width=0.024, z=0.237
            )
        for i in range(5):
            yy = y0 + i * p
            plate.strip(
                (x0, yy), (x0 + 5 * p, yy), (109, 116, 112), width=0.024, z=0.238
            )
        q = (x0 + w * p, y0 + h * p)
        plate.strip((x0, y0), q, PAINT[idx], width=0.23, z=0.282)
        plate.disk((x0, y0), 0.16, INK, z=0.31)
        ax.read(
            plate, f"run{letter}", w, q[1], PAINT[idx], z=0.355, marker="tip" + letter
        )
        ay.read(plate, f"rise{letter}", h, q[0], PAINT[idx], marker="tip" + letter)
        plate.label((x0 + 2.45, y0 + 2.79), letter, size=0.50)
    return plate


def launcher(state: dict[str, int]) -> Plate:
    plate = Plate("Indexed left-edge starting stations")
    y0, p = -3.12, 0.77
    for idx, letter in enumerate("ABCD"):
        x = -5.6 + 3.72 * idx
        a = Axis(letter, "y", y0, x - 0.78, p, 8)
        a.draw(plate, z=0.28)
        plate.rect((x, 0), (1.85, 6.65), (125, 134, 133), depth=0.18, z=0.17)
        plate.rect((x + 0.33, 0), (0.22, 6.4), (145, 151, 148), depth=0.22, z=0.248)
        value = state[f"start{letter}"]
        a.read(
            plate, f"start{letter}", value, x + 0.33, PAINT[idx], z=0.39, radius=0.195
        )
        plate.label((x, -3.93), letter, size=0.55)
    return plate


def receivers(state: dict[str, int]) -> Plate:
    plate = Plate("Receiver rail and open return bays")
    y0, p = -3.21, 0.40
    scale = Axis("e", "y", y0, -1.5, p, 16)
    scale.draw(plate, z=0.339)
    plate.rect((0, 0), (1.50, 6.55), (149, 102, 62), depth=0.2, z=0.16)
    plate.rect((0.28, 0.0), (1.13, 6.43), (65, 81, 88), depth=0.12, z=0.225)
    for index in (1, 2):
        low, high = (state[f"{word}{index}"] for word in ("low", "high"))
        a, b = y0 + p * low, y0 + p * high
        lo, hi = -0.38, 0.91
        plate.rect(
            ((lo + hi) / 2, (a + b) / 2),
            (hi - lo, b - a),
            (26, 40, 45),
            depth=0.11,
            z=0.30,
        )
        for item, v in (("low", low), ("high", high)):
            yy = y0 + p * v
            plate.strip((lo, yy), (hi, yy), CREAM, width=0.09, z=0.361)
            scale.read(plate, f"{item}{index}", v, 0.33, BRASS, z=0.391, radius=0.096)
    plate.label((2.42, -3.75), "RETURN RAIL", size=0.38)
    return plate


def foil() -> Plate:
    plate = Plate("Loose training rail")
    plate.rect((0, 0), (9.8, 1.06), (153, 100, 55), depth=0.28, z=0.24)
    for x in (-3.82, -0.56, 2.96):
        plate.disk((x, 0), 0.19, (127, 119, 92), z=0.43)
    plate.label((0, -1.2), "UNMOUNTED PRACTICE CUSHION", size=0.45)
    return plate


def geometry() -> Record:
    worlds = {"base": BASE, "twin": TWIN}

    def plates(variant: str) -> list[Plate]:
        state = worlds[variant]
        return [court(state), guide(state), launcher(state), receivers(state), foil()]

    return layout(NAMES, worlds, plates, answer)
