"""Indexed gangway pins, support elevations and finite crossbar widths."""

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import (
    BRASS,
    INK,
    ORIGIN,
    PAINT,
    UNIT,
    Plate,
    layout,
)

CASE_ID = "gangway_spans"
TITLE = "Gangway span survey"
QUESTION = (
    "On which lanes can the straight gangway seat in both sockets while its underside "
    "stays at least one grid unit above the crossbar? The socket centers and jig dowels "
    "sit on the marked unit lattice. The stock side view uses whole units along the bottom ruler and half-units on the vertical gauge. "
    "Select all that apply. One or more choices may be "
    "correct."
)
OPTIONS = {letter: f"Lane {letter}" for letter in "ABCD"}
QUERY = "fit_both_pins_and_clear_crossbar"
LETTERS = "ABCD"
PREFIX = ("span", "left", "right", "boss")
NAMES = tuple(f"{prefix}{letter}" for prefix in PREFIX for letter in LETTERS) + (
    "length",
    "underside_half_units",
)
BASE = dict(
    zip(NAMES, (12, 12, 12, 13, 1, 2, 2, 3, 6, 7, 2, 3, 1, 6, 0, 1, 13, 1), strict=True)
)
TWIN = BASE | {"length": 12}
CONTROLS = {
    "plan": (BASE | {"spanD": 9}, "A"),
    "near_bank": (BASE | {"leftD": 5}, "A"),
    "far_bank": (BASE | {"rightA": 2}, "D"),
    "crossbar_posts": (BASE | {"bossA": 5}, "D"),
    "lower_underside": (BASE | {"underside_half_units": 3}, ""),
}


def accepted(state: dict[str, int], letter: str) -> bool:
    span, left, right, boss = (state[f"{prefix}{letter}"] for prefix in PREFIX)
    rise = right - left
    measured = state["length"]
    underside = state["underside_half_units"] * measured

    return span**2 + rise**2 == measured**2 and all(
        2 * left * span + rise * x2 - underside >= 2 * (boss + 1) * span
        for x2 in (11, 13)
    )


def answer(state: dict[str, int]) -> str:
    return "".join(letter for letter in LETTERS if accepted(state, letter))


def plan(state: dict[str, int]) -> Plate:
    plate = Plate("Lane plan test sockets")
    scale, x0 = 0.86, -6.3
    for index, letter in enumerate(LETTERS):
        y = 3 - 2 * index
        color = PAINT[index]
        plate.rect((0, y), (14.5, 1.44), (133, 135, 136), z=0.13)
        plate.rect((0, y), (14.25, 1.19), (155, 153, 142), z=0.183)
        for step in range(15):
            x = x0 + step * scale
            plate.strip((x, y - 0.92), (x, y - 0.56), INK, width=0.026, z=0.221)
        plate.rect((x0 + 6 * scale, y), (scale, 1.18), BRASS, depth=0.1, z=0.21)
        plate.stud(f"{letter}_zero", (x0, y - 0.62), ORIGIN)
        plate.stud(f"{letter}_fourteen", (x0 + 14 * scale, y - 0.62), UNIT)
        plate.disk((x0, y), 0.22, color, z=0.24)
        plate.stud(
            f"{letter}_pin",
            (x0 + state[f"span{letter}"] * scale, y),
            color,
            radius=0.23,
        )
        plate.measuring(
            f"span{letter}",
            f"{letter}_pin",
            f"{letter}_zero",
            f"{letter}_fourteen",
            axis="x",
            units=14,
            value=state[f"span{letter}"],
        )
        plate.label((7.08, y), letter, size=0.47)
    return plate


def bank(state: dict[str, int], kind: str) -> Plate:
    titles = {
        "left": "Inlet socket bank",
        "right": "Outlet socket bank",
        "boss": "Crossbar top faces",
    }
    plate = Plate(titles[kind])
    origin, scale = -2.95, 0.81
    order = LETTERS if kind != "right" else LETTERS[::-1]
    for x, letter in zip((-5.6, -1.9, 1.9, 5.6), order, strict=True):
        key = LETTERS.index(letter)
        color = PAINT[key]
        top = origin + state[f"{kind}{letter}"] * scale
        plate.rect((x, 0.0), (2.82, 6.68), (137, 143, 147), z=0.147)
        for tick in range(9):
            y = origin + tick * scale
            plate.strip((x - 1.18, y), (x - 0.73, y), INK, width=0.023, z=0.201)
        plate.stud(f"{letter}_zero", (x - 0.48, origin), ORIGIN)
        plate.stud(f"{letter}_eight", (x - 0.48, origin + 8 * scale), UNIT)
        plate.rect(
            (x + 0.47, (top + origin - 0.2) / 2),
            (0.98, top - origin + 0.2),
            color,
            depth=0.15,
            z=0.21,
        )
        if kind == "boss":
            plate.rect((x + 0.47, top - 0.11), (1.55, 0.22), BRASS, depth=0.13, z=0.244)
        else:
            plate.disk((x + 0.46, top), 0.26, INK, z=0.32)
        plate.stud(f"{letter}_reading", (x + 0.45, top), color, z=0.36)
        plate.measuring(
            f"{kind}{letter}",
            f"{letter}_reading",
            f"{letter}_zero",
            f"{letter}_eight",
            axis="y",
            units=8,
            value=state[f"{kind}{letter}"],
        )
        plate.label((x, -3.67), letter, size=0.53)
    return plate


def stock(state: dict[str, int]) -> Plate:
    jig = Plate("Longitudinal side of the stock gangway")
    x0, scale = -6.2, 0.87
    length = state["length"]
    pin_level = 0.92
    underside = pin_level - state["underside_half_units"] * scale / 2
    top = pin_level + 0.54

    jig.rect((0, 0.42), (15.1, 4.6), (150, 151, 136), z=0.16)
    jig.rect(
        (x0 + length * scale / 2, (top + underside) / 2),
        (length * scale + 0.72, top - underside),
        (114, 77, 44),
        depth=0.24,
        z=0.22,
    )
    for x in (x0, x0 + length * scale):
        jig.disk((x, pin_level), 0.21, INK, z=0.38)
    for tick in range(15):
        x = x0 + tick * scale
        jig.strip((x, -0.93), (x, -1.32), INK, width=0.028, z=0.218)
    jig.stud("zero", (x0, -1.41), ORIGIN)
    jig.stud("fourteen", (x0 + 14 * scale, -1.41), UNIT)
    jig.stud("fixed", (x0, pin_level), BRASS, z=0.43)
    jig.stud("moving", (x0 + length * scale, pin_level), BRASS, z=0.43)
    jig.measuring(
        "length", "moving", "zero", "fourteen", axis="x", units=14, value=length
    )

    gauge_x = -7.05
    for step in range(5):
        y = underside + step * scale / 2
        jig.strip((gauge_x - 0.24, y), (gauge_x + 0.2, y), INK, width=0.027, z=0.22)
    jig.strip((gauge_x, underside), (x0 - 0.36, underside), ORIGIN, z=0.25)
    jig.strip((gauge_x, pin_level), (x0 - 0.23, pin_level), BRASS, z=0.25)
    jig.stud("underside", (gauge_x, underside), ORIGIN)
    jig.stud("gauge_top", (gauge_x, underside + 2 * scale), UNIT)
    jig.measuring(
        "underside_half_units",
        "fixed",
        "underside",
        "gauge_top",
        axis="y",
        units=4,
        value=state["underside_half_units"],
    )
    jig.label((0, -2.03), "RIGID TWO-PIN GANGWAY - SIDE", size=0.35)
    return jig


def foil() -> Plate:
    spare = Plate("Adjustable workshop gangway")
    spare.rect((-2.61, 0.3), (6.75, 1.21), (120, 80, 48), depth=0.28, z=0.22)
    spare.rect((2.44, 0.25), (6.9, 0.75), (133, 115, 84), depth=0.17, z=0.37)
    spare.rect((0, 0.31), (1.16, 1.35), (84, 96, 100), depth=0.18, z=0.45)
    for x in (-5.13, 0.0, 5.1):
        spare.disk((x, 0.28), 0.17, INK, z=0.544)
    spare.label((0, -1.5), "SLIDE AND LOCK", size=0.53)
    return spare


def plates(state: dict[str, int]) -> list[Plate]:
    return [
        plan(state),
        *(bank(state, key) for key in ("left", "right", "boss")),
        stock(state),
        foil(),
    ]


def geometry() -> Record:
    worlds = {"base": BASE, "twin": TWIN}
    return layout(NAMES, worlds, lambda variant: plates(worlds[variant]), answer)
