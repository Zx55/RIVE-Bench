"""The four panels' signed horizontal spans and their apparent widths."""

from dataclasses import dataclass, replace
from math import sqrt
from typing import Literal

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.case import View

Mode = Literal["primary", "other-x", "other-y", "other-approach"]
XY = tuple[float, float]
Color = tuple[int, int, int]
RADIUS = 0.074
POSTS = ((-7.65, -6.69), (7.65, -6.69), (-5.15, 6.69), (6.90, 6.69))
POST_HALF_WIDTH = 0.086
ANCHORS = ((-8.23, -7.02), (8.23, -7.02), (-8.23, 7.02), (8.23, 7.02))


@dataclass(frozen=True)
class Panel:
    letter: str
    center: XY
    span: XY
    color: Color


PANELS = (
    Panel("A", (-5.40, -4.75), (3.60, 3.20), (163, 76, 57)),
    Panel("B", (-2.00, 4.80), (1.72, -1.46), (49, 122, 118)),
    Panel("C", (0.98, -1.84), (2.55, 0.85), (187, 143, 74)),
    Panel("D", (6.18, -0.36), (1.62, -1.11), (131, 89, 144)),
)


def panels(mode: Mode) -> tuple[Panel, ...]:
    a, b, c, d = PANELS
    if mode == "other-x":
        return a, b, c, replace(d, span=(2.52, -1.11))
    if mode == "other-y":
        return a, b, replace(c, span=(2.55, -1.45)), d
    return PANELS


def ends(panel: Panel) -> tuple[XY, XY]:
    x, y = panel.center
    dx, dy = panel.span
    return (x - dx / 2, y - dy / 2), (x + dx / 2, y + dy / 2)


def view_sign(mode: Mode) -> int:
    return -1 if mode == "other-approach" else 1


def widths(mode: Mode) -> dict[str, float]:
    sign = view_sign(mode)
    return {
        p.letter: abs(p.span[0] - sign * p.span[1]) / sqrt(2) + 2 * RADIUS
        for p in panels(mode)
    }


def answer(mode: Mode) -> str:
    wide = widths(mode)
    return max(wide, key=wide.__getitem__)


CASE_ID = "diagonal_panels"
TITLE = "Sculptures on a diagonal approach"
QUERY = "signed_diagonal_apparent_width"
QUESTION = (
    "From the round viewing mark, look along its painted arrow. "
    "With parallel sightlines, which colored panel appears widest? Choose one."
)
OPTIONS = {
    "A": "The red panel",
    "B": "The teal panel",
    "C": "The ochre panel",
    "D": "The violet panel",
}
CORE = (1, 2, 3)
RELEASE = (1, 2, 4, 3)
STATES: dict[str, Mode] = {"base": "primary", "twin": "other-approach"}
PRIVATE: dict[int, tuple[int, Mode]] = {
    **{v + 10: (v, "other-x") for v in (1, 2, 3, 4)},
    **{v + 20: (v, "other-y") for v in (1, 2, 3, 4)},
}
REFERENCE_SPAN_MM = 2000
SPAN_ERROR_MM = 20
DIAMETER_MARGIN_MM = 8
DIAMETER_MM = 148
Vec3 = tuple[float, float, float]


def role_for(variant: str, identifier: int) -> tuple[int, Mode]:
    if identifier in PRIVATE:
        return PRIVATE[identifier]
    return identifier, STATES[variant]


def camera_setup(role: int) -> tuple[Vec3, Vec3, float, int, int]:
    return {
        1: ((0, -14, 2.12), (0, 0, 2.12), 4.12, 2304, 540),
        2: ((-14, 0, 2.12), (0, 0, 2.12), 4.12, 2010, 540),
        3: ((0, 1.50, 27), (0, 1.50, 0), 20.20, 1600, 1310),
        4: ((-1.33, -9.50, 2.12), (-5.4, -4.75, 1.42), 42, 1400, 1000),
    }[role]


def view(identifier: int) -> View:
    role, _ = role_for("base", identifier)
    eye, aim, _, _, _ = camera_setup(role)
    return View(identifier, f"Plaza sculpture {identifier:02d}", eye, aim, 36)


def mm(values: XY) -> list[int]:
    return [round(1000 * v) for v in values]


def measurement(mode: Mode) -> Record:
    return {
        "view_diagonal": view_sign(mode),
        "panel": {
            p.letter: {"span_mm": mm(p.span), "ends_mm": [mm(a) for a in ends(p)]}
            for p in panels(mode)
        },
        "answer": answer(mode),
    }


def geometry() -> Record:
    return {
        "states": {tag: measurement(mode) for tag, mode in STATES.items()},
        "controls": {mode: measurement(mode) for mode in ("other-x", "other-y")},
        "diameter_mm": DIAMETER_MM,
        "diameter_tolerance_mm": DIAMETER_MARGIN_MM,
        "span_tolerance_mm": SPAN_ERROR_MM,
        "common_post_reference_mm": REFERENCE_SPAN_MM,
        "anchor_mm": [mm(v) for v in ANCHORS],
        "support_post_mm": [mm(v) for v in POSTS],
        "post_half_width_mm": round(1000 * POST_HALF_WIDTH),
    }
