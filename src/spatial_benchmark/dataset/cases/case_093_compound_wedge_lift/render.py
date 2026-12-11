"""Matched elevation views of two ramp modules, their carriage and its stops."""

from spatial_benchmark.dataset.authoring.spec import (
    Capture,
    CaptureSession,
    Record,
    RenderRequest,
)
from spatial_benchmark.dataset.authoring.survey_chart import (
    Chart,
    Point,
    Rgb,
    chart_session,
)
from spatial_benchmark.dataset.case import RenderPreset

from .layout import GRID_MM, role_for

FLOOR = (183, 168, 146)
TICK = (108, 101, 92)
DARK = (70, 85, 97)
STEEL = (153, 167, 169)
GOLD = (208, 153, 57)
TEAL = (46, 118, 123)
BLUE = (40, 151, 206)
WHITE = (241, 222, 162)
RED = (184, 65, 52)
ORANGE = (219, 105, 29)
WOOD = (167, 125, 88)
OPTIONS = ((181, 71, 63), (201, 146, 54), (64, 122, 177), (52, 147, 113))


def station(c: Chart) -> None:
    c.box("Timber backing surveyed side-on", (0, 0), (11, 8, 0.20), -0.18, FLOOR)
    for i in range(-5, 6):
        c.rod("Marked survey line", (i, -4), (i, 4), 0.015, -0.069, TICK)
        c.rod("Marked survey line", (-5, i), (5, i), 0.015, -0.069, TICK)
    for key, p, color in (
        ("origin", (-4.55, -3.05), WHITE),
        ("east", (-2.55, -3.05), ORANGE),
        ("north", (-4.55, -1.05), BLUE),
    ):
        c.disc("A fixed reference stud", p, 0.16, 0.10, -0.012, DARK)
        c.witness(key, p, color, 0.07, 0.093)


def corner(c: Chart, key: str, p: Point, color: Rgb, depth: float = 0.48) -> None:
    c.disc("Raised metal position pin", p, 0.14, 0.12, depth - 0.07, STEEL)
    c.witness(key, p, color, depth, 0.081)


def wedge(c: Chart, model: Record, role: int, spare: bool = False) -> None:
    slope = model["slopes"][0 if role == 1 else 1] / 2 if not spare else 0.74
    start = (-2.95, -1.58)
    end = (1.90, -1.58 + 4.85 * slope)
    c.box("Horizontal flat reference strip", (0, -1.94), (7.5, 0.21, 0.27), 0.24, DARK)
    c.recess_profile(
        "Solid machined ramp body",
        ((-3.8, -1.88), (-3.8, -1.58), start, end, (end[0], -1.88)),
        0.22,
        0.32,
        TEAL if role == 2 else GOLD,
    )
    c.rod("Upper ramp edge", start, end, 0.042, 0.40, STEEL)
    corner(c, "start", start, RED)
    corner(c, "end", end, GOLD)
    c.box(
        "Datum lug on the installed module",
        (-2.28, -0.64),
        (0.45, 0.22, 0.12),
        0.26,
        TEAL if role == 1 else GOLD,
    )
    if spare:
        c.disc(
            "Round sleeve does not fit the keyed jig",
            (2.8, -1.77),
            0.22,
            0.13,
            0.39,
            STEEL,
        )


def followers(c: Chart, model: Record) -> None:
    c.box(
        "Installed keyed horizontal slide", (0, -2.86), (7.34, 0.19, 0.23), 0.22, STEEL
    )
    corner(c, "origin_hook", (-3.0, -2.8), WHITE, 0.51)
    corner(c, "travel_stop", (3.0, -2.8), RED, 0.51)
    for index, (value, rgb) in enumerate(
        zip(model["onsets"], (TEAL, GOLD), strict=True)
    ):
        x = value / GRID_MM - 3
        z = -0.78 + index * 0.77
        c.box(
            "Fitted square follower guide",
            (x, z - 0.38),
            (0.34, 0.73, 0.19),
            0.29,
            STEEL,
        )
        c.rod("Installed roller index line", (x, -2.7), (x, z), 0.021, 0.22, TICK)
        corner(c, f"onset{index}", (x, z), rgb, 0.52)
    z = model["initial"] / GRID_MM - 2.8
    c.box(
        "Finger witness with visible top corner",
        (-3, z - 0.34),
        (0.19, 0.68, 0.34),
        0.30,
        GOLD,
    )
    corner(c, "top", (-3, z), GOLD, 0.57)


def shoulders(c: Chart, model: Record) -> None:
    corner(c, "origin_hook", (-3.0, -2.8), WHITE, 0.50)
    c.box("Fixture holding shoulder samples", (0, 4.89), (8.0, 0.24, 0.35), 0.24, DARK)
    corner(c, "top_guard", (-3.1, 4.75), RED, 0.50)
    for index, (letter, (lo, hi, z), color) in enumerate(
        zip("ABCD", model["stops"], OPTIONS, strict=True)
    ):
        x0, x1 = lo / GRID_MM - 3, hi / GRID_MM - 3
        bottom = z / GRID_MM - 2.8
        c.box(
            f"Removable shoulder sample {letter}",
            ((x0 + x1) / 2, (bottom + 4.75) / 2),
            (x1 - x0, 4.75 - bottom, 0.28),
            0.30,
            color,
        )
        corner(c, f"{letter}_lo", (x0, bottom), color, 0.50)
        corner(c, f"{letter}_hi", (x1, bottom), color, 0.50)
        c.text(
            "Stamped keeper letter",
            letter,
            ((x0 + x1) / 2, 2.2 - index * 0.15),
            0.478,
            0.22,
            WHITE,
        )


def session(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    def make(capture: Capture, dressed: bool) -> Chart:
        role, name = role_for(capture.variant, capture.view.id)
        chart = (
            Chart((0, 0.68), 12.4, upright=True)
            if role == 4
            else Chart((0, 0), 10.0, upright=True)
        )
        station(chart)
        model = layout["states"][name]
        if role in (1, 2, 5):
            wedge(chart, model, role, spare=role == 5)
        elif role == 3:
            followers(chart, model)
        else:
            shoulders(chart, model)
        if dressed:
            chart.box(
                "Carpenter's loose sanding block",
                (-3.9, 1.45),
                (0.54, 0.81, 0.18),
                0.09,
                WOOD,
            )
            chart.disc("Loose test washer", (3.8, -1.5), 0.23, 0.13, 0.21, GOLD)
            chart.rod(
                "Mounted unused tool hanger",
                (3.31, 1.13),
                (4.1, 1.47),
                0.095,
                0.16,
                DARK,
            )
        return chart

    return chart_session(layout, request, preset, make)
