"""Independent ramp-grade sections and two mounting-limit settings."""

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

CASE_ID = "ramp_grade_limits"
TITLE = "Surveyed ramp grades"
QUESTION = (
    "Which lettered ramp is steeper than the lower test gauge and gentler than the "
    "upper test gauge? Choose one."
)
OPTIONS = {letter: f"Ramp {letter}" for letter in "ABCD"}
QUERY = "slope_between_two_fixture_limits"
NAMES = (
    "lo_rise",
    "lo_run",
    "hi_rise",
    "hi_run",
    *(f"rise{i}" for i in range(4)),
    *(f"run{i}" for i in range(4)),
    *(f"match{i}" for i in range(4)),
)
BASE = dict(zip(NAMES, (2, 6, 4, 6, 3, 1, 4, 2, 4, 4, 4, 4, 0, 1, 2, 3), strict=True))
TWIN = BASE | {"lo_rise": 4, "hi_rise": 5}


def answer(state: dict[str, int]) -> str:
    letters = []
    for j, letter in enumerate("ABCD"):
        i = state[f"match{j}"]
        h, w = state[f"rise{i}"], state[f"run{i}"]
        if (
            state["lo_rise"] * w < h * state["lo_run"]
            and h * state["hi_run"] < state["hi_rise"] * w
        ):
            letters.append(letter)
    return "".join(letters)


CONTROLS = {"remapped_slots": (BASE | {"match0": 3, "match3": 0}, "A")}


def plan(state: dict[str, int]) -> Plate:
    plate = Plate("Lettered maintenance ramp plan")
    for j, letter in enumerate("ABCD"):
        y = 2.84 - 1.88 * j
        i = state[f"match{j}"]
        plate.rect((-0.31, y), (11.52, 0.94), (124, 137, 139), depth=0.15, z=0.14)
        for x in (-5.29, 4.65):
            plate.rect((x, y), (0.69, 1.12), CREAM, depth=0.10, z=0.21)
        for edge in (-0.28, 0.28):
            plate.strip(
                (-4.82, y + edge), (4.18, y + edge), (167, 177, 179), width=0.05, z=0.22
            )
        plate.stud(f"slot{j}", (-5.29, y), PAINT[i], radius=0.23, z=0.32)
        plate.label((5.83, y), letter, size=0.52)
    return plate


def grades(state: dict[str, int]) -> Plate:
    plate = Plate("Side survey sections, keyed by inset")
    for row, i in enumerate((2, 0, 3, 1)):
        x = -5.85 + 7.68 * (row % 2)
        y = 0.60 - 3.89 * (row // 2)
        p = 0.62
        ax = Axis(f"x{i}", "x", x, y - 0.35, p, 6)
        ay = Axis(f"y{i}", "y", y, x - 0.52, p, 5)
        ax.draw(plate, z=0.33)
        ay.draw(plate, z=0.33)
        w, h = state[f"run{i}"], state[f"rise{i}"]
        tip = (x + w * p, y + h * p)
        plate.rect((x + 1.41, y + 1.25), (3.88, 3.01), (137, 147, 145), z=0.14)
        plate.strip((x, y), tip, PAINT[i], width=0.24, z=0.245)
        for j in range(6):
            xx = x + j * p
            plate.strip((xx, y), (xx, y + 4 * p), (112, 123, 120), width=0.025, z=0.195)
        for j in range(5):
            yy = y + j * p
            plate.strip((x, yy), (x + 5 * p, yy), (112, 123, 120), width=0.025, z=0.196)
        plate.stud(f"key{i}", (x, y), PAINT[i], radius=0.145, z=0.36)
        ax.read(plate, f"run{i}", w, tip[1], PAINT[i], z=0.34, marker=f"high{i}")
        ay.read(plate, f"rise{i}", h, tip[0], PAINT[i], marker=f"high{i}")
    return plate


def limits(state: dict[str, int]) -> Plate:
    plate = Plate("Installed two-gauge carrier")
    for idx, kind in enumerate(("lo", "hi")):
        x, y = -5.90 + 7.32 * idx, -2.92
        p = 0.76
        a = Axis(f"x{idx}", "x", x, y - 0.43, p, 7)
        b = Axis(f"y{idx}", "y", y, x - 0.62, p, 7)
        for s in (a, b):
            s.draw(plate, z=0.32)
        plate.rect(
            (x + 2.14, y + 2.33), (5.19, 5.49), (144, 149, 146), depth=0.20, z=0.15
        )
        for j in range(8):
            xx = x + j * p
            plate.strip((xx, y), (xx, y + 6 * p), (112, 121, 116), width=0.026, z=0.262)
            yy = y + j * p
            plate.strip((x, yy), (x + 7 * p, yy), (112, 121, 116), width=0.026, z=0.263)
        w, h = state[f"{kind}_run"], state[f"{kind}_rise"]
        q = (x + w * p, y + h * p)
        plate.strip((x, y), q, (126, 87, 49), width=0.31, z=0.282)
        plate.disk((x, y), 0.23, INK, z=0.35)
        a.read(plate, f"{kind}_run", w, q[1], BRASS, z=0.42, marker=f"tip{idx}")
        b.read(plate, f"{kind}_rise", h, q[0], BRASS, marker=f"tip{idx}")
        plate.label(
            (x + 2.79, y + 5.81), "LOWER" if kind == "lo" else "UPPER", size=0.49
        )
    return plate


def loose() -> Plate:
    plate = Plate("Single hinged loading guide")
    plate.rect((0, -0.2), (9.56, 3.12), (151, 121, 88), depth=0.23, z=0.17)
    plate.strip((-4.51, -1.17), (4.56, 1.39), (114, 128, 127), width=0.43, z=0.39)
    plate.disk((-4.51, -1.17), 0.42, INK, z=0.44)
    plate.rect((4.54, 1.39), (0.89, 0.80), BRASS, depth=0.12, z=0.42)
    plate.rect((4.54, 1.39), (0.38, 0.34), INK, depth=0.04, z=0.504)
    plate.label((0, -3.38), "LOADING GUIDE", size=0.39)
    return plate


def geometry() -> Record:
    worlds = {"base": BASE, "twin": TWIN}

    def plates(v: str) -> list[Plate]:
        state = worlds[v]
        return [plan(state), grades(state), limits(state), loose()]

    return layout(NAMES, worlds, plates, answer)
