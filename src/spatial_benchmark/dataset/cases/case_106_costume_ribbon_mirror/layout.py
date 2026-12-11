"""Axial reflection, installed mirror limits, and the open path of both ribbon edges."""

from fractions import Fraction

from spatial_benchmark.dataset.authoring.optics_survey import (
    BRASS,
    IVORY,
    RUST,
    STEEL,
    TEAL,
    WOOD,
    OpticalSurvey,
)
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import Plate, layout

CASE_ID = "costume_ribbon_mirror"
TITLE = "Whole ribbon in the fitted mirror"
QUESTION = (
    "From which eye position is the entire blue ribbon visible in the fitted mirror? "
    "The eyes and ribbon share one height. Choose one."
)
OPTIONS = {c: f"Eye {c}" for c in "ABCD"}
QUERY = "room_costume_ribbon_mirror"
NAMES = (
    "near_lo",
    "near_hi",
    "ribbon_lo",
    "ribbon_hi",
    "inner_lo",
    "inner_hi",
    "eyeA",
    "eyeB",
    "eyeC",
    "eyeD",
    "railOne_lo",
    "railOne_hi",
    "railTwo_lo",
    "railTwo_hi",
    "detent",
)
BASE = dict(
    zip(NAMES, (-6, 8, 7, 11, -2, 9, -14, -8, -2, 4, 3, 10, -1, 6, -2), strict=True)
)
TWIN = BASE | {"detent": 2}
CONTROLS = {
    "without_near_survey": (BASE | {"eyeA": -2, "eyeC": -14}, "A"),
    "without_ribbon": (BASE | {"ribbon_lo": 5, "ribbon_hi": 9}, "D"),
    "without_rail": (BASE | {"railOne_lo": -2, "railOne_hi": 5}, "B"),
    "without_latch": (TWIN, "B"),
    "without_inner_mask": (BASE | {"inner_lo": 4, "inner_hi": 11}, "D"),
    "point_ribbon": (BASE | {"ribbon_lo": 9, "ribbon_hi": 9}, "BCD"),
    "unbounded_pane": (BASE | {"railOne_lo": -20, "railOne_hi": 20}, "BC"),
}
MIRROR_X = 16
RIBBON_X = 8
VIRTUAL_X = 2 * MIRROR_X - RIBBON_X
NEAR_X = 6
INNER_X = 13


def project(state: dict[str, int], letter: str, x: int) -> tuple[Fraction, Fraction]:
    eye = state["eye" + letter]
    return (
        Fraction((VIRTUAL_X - x) * eye + x * state["ribbon_lo"], VIRTUAL_X),
        Fraction((VIRTUAL_X - x) * eye + x * state["ribbon_hi"], VIRTUAL_X),
    )


def answer(state: dict[str, int], *, omit_return: bool = False) -> str:
    installed = "railOne" if state["detent"] < 0 else "railTwo"
    surfaces = [(NEAR_X, "near"), (INNER_X, "inner"), (MIRROR_X, installed)]
    if not omit_return:
        surfaces.append((2 * MIRROR_X - INNER_X, "inner"))
    choices = []
    for c in OPTIONS:
        if all(
            state[name + "_lo"] < lo <= hi < state[name + "_hi"]
            for x, name in surfaces
            for lo, hi in (project(state, c, x),)
        ):
            choices.append(c)
    return "".join(choices)


def mask(
    p: OpticalSurvey,
    state: dict[str, int],
    name: str,
    x: int,
    body: tuple[float, float],
    color: tuple[int, int, int],
) -> None:
    lo, hi = state[name + "_lo"], state[name + "_hi"]
    p.wall((x, body[0]), (x, lo), color, thickness=0.11, height=0.47)
    p.wall((x, hi), (x, body[1]), color, thickness=0.11, height=0.47)
    for suffix, y in (("_lo", lo), ("_hi", hi)):
        key = name + suffix
        p.witness(key, (x, y), y=key, color=IVORY, z=1.02)


def divider(state: dict[str, int]) -> Plate:
    p = OpticalSurvey(
        "EYES AND NEAR DIVIDER / X=0 AND X=6", (-2, 8, -17, 11), theme="clay"
    )
    mask(p, state, "near", NEAR_X, (-16.4, 10.5), WOOD)
    for c in OPTIONS:
        key = "eye" + c
        y = state[key]
        p.accent((0, y), STEEL, radius=0.28)
        p.witness(key, (0, y), y=key, label=c)
    return p.plate


def ribbon(state: dict[str, int]) -> Plate:
    p = OpticalSurvey("BLUE RIBBON / X=8", (4, 13, 1, 15), theme="linen")
    lo, hi = state["ribbon_lo"], state["ribbon_hi"]
    p.rect((RIBBON_X - 0.36, (lo + hi) / 2), (0.44, hi - lo + 0.60), WOOD, height=0.27)
    p.rail((RIBBON_X, lo), (RIBBON_X, hi), (72, 115, 193), width=0.22)
    p.witness("ribbon_lo", (RIBBON_X, lo), y="ribbon_lo", color=(72, 115, 193))
    p.witness("ribbon_hi", (RIBBON_X, hi), y="ribbon_hi", color=(72, 115, 193))
    return p.plate


def rail(state: dict[str, int]) -> Plate:
    p = OpticalSurvey(
        "MIRROR RAIL STOPS / PANE PLANE X=16", (-1, 10, -5, 13), theme="slate"
    )
    for column, prefix, symbol in ((2, "railOne", "I"), (7, "railTwo", "II")):
        lo, hi = state[prefix + "_lo"], state[prefix + "_hi"]
        p.rect((column, 4.1), (2.18, 15.6), WOOD, height=0.20)
        p.rail((column, lo), (column, hi), STEEL, width=0.21)
        p.text((column, 11.5), symbol, size=0.37, z=0.54)
        for suffix, y in (("_lo", lo), ("_hi", hi)):
            key = prefix + suffix
            p.rect((column, y), (0.72, 0.40), BRASS, height=0.34, foot=0.46)
            p.witness(key, (column, y), y=key, z=1.02)
    return p.plate


def latch(state: dict[str, int]) -> Plate:
    p = OpticalSurvey("FITTED CARRIAGE / INDEX LATCH", (-6, 6, 0, 6), theme="linen")
    p.rect((0, 3), (8.8, 2.40), WOOD, height=0.29)
    p.rail((-4, 3), (4, 3), STEEL, width=0.30)
    for x, symbol in ((-2, "I"), (2, "II")):
        p.rect((x, 3), (0.74, 0.78), STEEL, height=0.21, foot=0.54)
        p.text((x, 4.20), symbol, size=0.37, z=0.68)
    x = state["detent"]
    p.rect((x, 3), (0.52, 1.08), BRASS, height=0.37, foot=0.66)
    p.witness("detent", (x, 3), x="detent", color=RUST, z=1.10)
    return p.plate


def inner(state: dict[str, int]) -> Plate:
    p = OpticalSurvey("INNER OPAQUE MASK / X=13", (8, 19, -6, 13), theme="slate")
    mask(p, state, "inner", INNER_X, (-5.5, 12.5), RUST)
    return p.plate


def spare() -> Plate:
    p = OpticalSurvey("COSTUME LOOKBOOK / SEWING TABLE", (0, 9, -3, 3), theme="clay")
    p.rect((4.4, 0.0), (6.6, 4.1), WOOD, height=0.48)
    p.rect((4.4, 0.1), (4.3, 2.0), STEEL, height=0.17, foot=0.71)
    p.segment((2.5, -0.65), (6.2, 0.78), IVORY, width=0.11, height=0.89)
    p.segment((1.9, 1.2), (6.4, 1.2), TEAL, width=0.21, height=0.81)
    return p.plate


def plates(state: dict[str, int]) -> list[Plate]:
    return [
        divider(state),
        ribbon(state),
        rail(state),
        latch(state),
        inner(state),
        spare(),
    ]


def geometry() -> Record:
    worlds = {"base": BASE, "twin": TWIN}
    return layout(NAMES, worlds, lambda variant: plates(worlds[variant]), answer)
