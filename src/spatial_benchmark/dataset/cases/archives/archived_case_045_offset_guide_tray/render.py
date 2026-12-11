"""Three registered tray and partition surveys with a physical spare."""

from spatial_benchmark.dataset.authoring.spec import (
    Capture,
    CaptureSession,
    Record,
    RenderRequest,
)
from spatial_benchmark.dataset.authoring.survey_chart import (
    Chart,
    chart_session,
)
from spatial_benchmark.dataset.case import RenderPreset

from .layout import GRID_MM, role_for

STEEL = (150, 166, 168)
IRON = (77, 80, 91)
WOOD = (181, 145, 110)
BASE = (188, 181, 168)
GOLD = (220, 158, 57)
TEAL = (48, 119, 123)
RED = (172, 57, 58)
BLUE = (47, 154, 203)
WHITE = (235, 222, 171)
ORANGE = (214, 109, 42)
KNOTS = ((176, 81, 57), (207, 142, 59), (58, 122, 179), (57, 153, 105))


def tray_marks(chart: Chart) -> None:
    chart.box("Workshop supporting plane", (0, 0), (11, 8, 0.20), -0.19, BASE)
    for i in range(-5, 6):
        chart.rod(
            "Recessed small alignment ticks", (i, -4), (i, 4), 0.015, -0.082, STEEL
        )
        chart.rod(
            "Recessed small alignment ticks", (-5, i), (5, i), 0.015, -0.082, STEEL
        )
    for key, pos, rgb in (
        ("origin", (-4.4, -2.8), WHITE),
        ("east", (-2.4, -2.8), ORANGE),
        ("north", (-4.4, -0.8), BLUE),
    ):
        chart.disc("Survey bolt", pos, 0.16, 0.10, -0.012, IRON)
        chart.witness(key, pos, rgb, 0.07, 0.095)


def underside(chart: Chart, world: Record, spare: bool = False) -> None:
    chart.box("Working tray footplate", (0, 0), (6.8, 3.65, 0.2), 0.22, WOOD)
    for x in (-1.0, 1.3):
        chart.rod(
            "Distinguishable runner extrusion", (x, -1.6), (x, 1.6), 0.23, 0.40, STEEL
        )
    if not spare:
        chart.box("Brass asymmetric rail key", (-1, 0), (0.41, 0.32, 0.18), 0.50, GOLD)
        chart.witness("key", (-1, 0), GOLD, 0.612, 0.093)
    x = -1 + world["offset"] / GRID_MM
    chart.disc("Red rail datum with attached fastener", (x, 0), 0.18, 0.16, 0.47, RED)
    chart.witness("datum", (x, 0), RED, 0.585, 0.094)
    chart.rod(
        "Inset secondary wear groove", (-2.4, -0.88), (2.65, -0.88), 0.069, 0.36, TEAL
    )


def side(chart: Chart, world: Record) -> None:
    chart.box("Level tray loading rail", (0, -0.16), (6.8, 0.33, 0.25), 0.18, IRON)
    chart.box("Installed tray wood frame", (-0.08, 0.65), (6.0, 1.31, 0.36), 0.28, WOOD)
    chart.disc("Same red mounting datum", (0, 0.55), 0.21, 0.2, 0.47, RED)
    chart.witness("datum", (0, 0.55), RED, 0.615, 0.095)
    chart.witness("base", (1.1, 0), GOLD, 0.51, 0.092)
    lower, upper = (value / GRID_MM for value in world["height"])
    chart.box(
        "Solid black rubber lifting handgrip",
        (0.8, (lower + upper) / 2),
        (0.60, upper - lower, 0.27),
        0.43,
        IRON,
    )
    chart.box(
        "Pole attached to fixed tray grip",
        (0.74, (lower + 1.1) / 2),
        (0.14, lower - 1.1 if lower > 1.1 else 0.16, 0.23),
        0.40,
        STEEL,
    )
    chart.witness("grip_lo", (0.50, lower), TEAL, 0.604, 0.067)
    chart.witness("grip_hi", (1.10, upper), TEAL, 0.604, 0.067)


def partition(chart: Chart, world: Record) -> None:
    for x in (-3.48, 3.48):
        chart.box("Fixed partition jamb", (x, 1.3), (0.52, 3.28, 0.30), 0.23, IRON)
    chart.box(
        "Crossbar holding the four tassels", (0, 2.87), (7.4, 0.28, 0.27), 0.28, STEEL
    )
    chart.box("Matching ground rail datum", (0, -0.13), (6.58, 0.25, 0.29), 0.22, WOOD)
    chart.box("Brass keyed notch", (-1, 0), (0.35, 0.24, 0.145), 0.42, GOLD)
    chart.witness("key", (-1, 0), GOLD, 0.515, 0.091)
    for letter, (x, z), color in zip("ABCD", world["knots"], KNOTS, strict=True):
        p = (x / GRID_MM, z / GRID_MM)
        chart.rod(f"Suspension for knot {letter}", (p[0], 2.77), p, 0.025, 0.49, color)
        chart.disc(f"Real fabric knot {letter}", p, 0.121, 0.11, 0.53, color)
        chart.witness(letter, p, color, 0.608, 0.075)
        chart.text(
            f"Station tag {letter}", letter, (p[0] + 0.29, p[1] + 0.16), 0.058, 0.23
        )


def session(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    def make(capture: Capture, dressed: bool) -> Chart:
        role, scene = role_for(capture.variant, capture.view.id)
        c = Chart((0, 0), 10, upright=role in (2, 3))
        tray_marks(c)
        world = layout["states"][scene]
        if role in (1, 4):
            underside(c, world, spare=role == 4)
        elif role == 2:
            side(c, world)
        else:
            partition(c, world)
        if dressed:
            c.box("Storage clasp bin", (-4.02, 2.56), (0.8, 0.60, 0.18), 0.10, TEAL)
            c.disc("Loose dust cap", (4.05, -2.4), 0.23, 0.16, 0.16, WOOD)
            c.rod("Spare clamp lever", (3.84, 2.36), (4.52, 2.72), 0.12, 0.19, IRON)
        return c

    return chart_session(layout, request, preset, make)
