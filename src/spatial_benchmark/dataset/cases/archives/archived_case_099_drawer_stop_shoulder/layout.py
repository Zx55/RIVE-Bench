"""Seat and independent nose positions from a physical drawer stop fixture."""

from spatial_benchmark.dataset.authoring.optics_survey import (
    BRASS,
    IVORY,
    RUST,
    STEEL,
    WOOD,
    OpticalSurvey,
    spare_plate,
)
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import Plate, layout

CASE_ID = "drawer_stop_shoulder"
TITLE = "Drawer Stop Shoulder"
BASE = dict(line=7, nose_a=4, nose_b=16, nose_c=10, nose_d=20, shoulder=8)
TWIN = BASE | {"shoulder": 0}
CONTROLS = {"handle_datum": (TWIN, "BCD")}


def answer(s: dict[str, int]) -> str:
    return "".join(
        c for c in "ABCD" if s["nose_" + c.lower()] - s["shoulder"] > s["line"]
    )


def cabinet(s: dict[str, int]) -> Plate:
    p = OpticalSurvey("CABINET LATCH / RELEASE", (-1, 8, 0, 6), x_ticks=2, theme="clay")
    p.rect((3.65, 3), (8.2, 2.6), WOOD, height=0.21)
    p.rect((3.66, 3.12), (8.14, 0.79), STEEL, height=0.22, foot=0.43)
    line = s["line"] / 2
    p.wall((line, 2.15), (line, 4.30), RUST, thickness=0.14, height=0.46)
    p.witness("line", (s["line"], 3), x="line", color=BRASS, z=1.18)
    p.arrow((0.9, 2.47), (2.4, 2.47), BRASS)
    p.text((4.45, 4.7), "Release line")
    return p.plate


def loose(s: dict[str, int]) -> Plate:
    p = OpticalSurvey(
        "REPLACEMENT STOPS / FRONT HANDLES", (-1, 11, 0, 9), x_ticks=2, theme="linen"
    )
    for i, c in enumerate("abcd"):
        y = 1.35 + 1.74 * i
        edge = s["nose_" + c] / 2
        p.rect((5, y), (10.4, 0.72), WOOD, height=0.14)
        p.rect((edge / 2, y), (edge + 0.08, 0.50), STEEL, height=0.26)
        p.rect((0, y), (0.28, 0.98), RUST, height=0.39)
        p.rect((edge, y), (0.28, 0.58), BRASS, height=0.29, foot=0.48)
        p.witness("nose_" + c, (s["nose_" + c], y), x="nose_" + c, color=IVORY, z=1.18)
        p.text((-0.62, y), c.upper(), size=0.33)
    return p.plate


def seat(s: dict[str, int]) -> Plate:
    p = OpticalSurvey(
        "SEATED INSERT / UNDERSIDE", (-1, 8, 0, 6), x_ticks=2, theme="slate"
    )
    x = s["shoulder"] / 2
    p.rect((3.55, 3.05), (8.15, 2.15), STEEL, height=0.27)
    p.rect((0, 3.05), (0.42, 1.2), RUST, height=0.24, foot=0.49)
    for y in (2.65, 3.48):
        p.rect((x, y), (0.51, 0.42), BRASS, height=0.29, foot=0.56)
    p.rect((x + 0.47, 3.11), (0.44, 1.05), (90, 104, 111), height=0.31, foot=0.54)
    p.witness("shoulder", (s["shoulder"], 3), x="shoulder", color=IVORY, z=1.18)
    p.text((x + 0.70, 4.43), "Contact shoulder")
    return p.plate


def plates(s: dict[str, int]) -> list[Plate]:
    return [
        cabinet(s),
        loose(s),
        seat(s),
        spare_plate("TRANSPORT CRADLE", "Shipping lock", fixture="tray"),
    ]


def geometry() -> Record:
    worlds = {"base": BASE, "twin": TWIN}
    return layout(tuple(BASE), worlds, lambda v: plates(worlds[v]), answer)
