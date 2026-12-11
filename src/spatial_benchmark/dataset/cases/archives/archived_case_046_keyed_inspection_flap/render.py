"""Photograph a real open window frame and four painted full-footprint targets."""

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

from .layout import GRID_MM, PINS, role_for

WOOD = (182, 141, 102)
SLATE = (66, 90, 103)
IRON = (83, 92, 99)
GOLD = (221, 154, 51)
BLUE = (42, 152, 200)
OCHRE = (211, 99, 35)
GREY = (193, 184, 163)
CREAM = (245, 220, 151)
RED = (191, 69, 50)
COLORS = ((176, 75, 64), (201, 141, 55), (63, 107, 158), (54, 149, 121))


def chart_marks(c: Chart) -> None:
    c.box("Broad fitted workbench", (0, 0), (11, 8, 0.22), -0.17, WOOD)
    for i in range(-5, 6):
        c.rod("Painted coordinate guide", (i, -4), (i, 4), 0.022, -0.049, GREY)
        c.rod("Painted coordinate guide", (-5, i), (5, i), 0.022, -0.049, GREY)
    for name, pos, color in (
        ("origin", (-4.38, -2.8), CREAM),
        ("east", (-2.38, -2.8), OCHRE),
        ("north", (-4.38, -0.8), BLUE),
    ):
        c.disc("Bolted datum collar", pos, 0.16, 0.08, 0.03, IRON)
        c.witness(name, pos, color, 0.086, 0.095)


def rectangle_marks(c: Chart, key: str, coords: list[int], z: float, rgb: Rgb) -> None:
    x1, x2, y1, y2 = (v / GRID_MM for v in coords)
    for corner, p in (("lo", (x1, y1)), ("hi", (x2, y2))):
        c.witness(key + corner, p, rgb, z, 0.064)


def hinge(
    c: Chart, kind: str, spot: Point, loose: bool, form: str | None = None
) -> None:
    as_square = (kind == "square") if form is None else form == "square"
    if as_square:
        c.box(
            f"Square hinge {kind}",
            spot,
            (0.39, 0.39, 0.13),
            0.32,
            IRON if loose else GOLD,
        )
    else:
        c.disc(f"Round hinge {kind}", spot, 0.23, 0.13, 0.32, IRON if loose else GOLD)
    c.witness(kind, spot, GOLD if as_square else BLUE, 0.43, 0.094)


def flap(c: Chart, world: Record, spare: bool = False) -> None:
    box = [-335, -165, -20, 120] if spare else world["flap_window"]
    a, b, u, v = (coord / GRID_MM for coord in box)
    # Four overlapping steel rails define the complete open rectangular window.
    for lo, hi, bottom, top in (
        (-4, a, -2, 2),
        (b, 4, -2, 2),
        (a, b, -2, u),
        (a, b, v, 2),
    ):
        c.box(
            "Bounded metal flap rail",
            ((lo + hi) / 2, (bottom + top) / 2),
            (hi - lo, top - bottom, 0.22),
            0.19,
            SLATE,
            0.012,
        )
    rectangle_marks(c, "window", box, 0.324, RED)
    for name, (x, y) in zip(("square", "round"), PINS, strict=True):
        hinge(c, name, (x / GRID_MM, y / GRID_MM), True, "round" if spare else None)
    c.rod("Kept-face engraved stripe", (-2.9, 1.47), (-2.15, 1.47), 0.08, 0.325, GOLD)


def shelf(c: Chart, world: Record) -> None:
    c.box("Stationary wood receiver panel", (0, 0), (8.0, 4.0, 0.22), 0.15, GREY)
    for key, (x, y) in zip(("square", "round"), PINS, strict=True):
        sign = -1 if world["turn"] else 1
        hinge(c, key, (sign * x / GRID_MM, sign * y / GRID_MM), False)
    for letter, coordinates, rgb in zip("ABCD", world["patches"], COLORS, strict=True):
        left, right, bottom, top = (value / GRID_MM for value in coordinates)
        point = ((left + right) / 2, (bottom + top) / 2)
        c.box(
            f"Full painted area {letter}",
            point,
            (right - left, top - bottom, 0.007),
            0.273,
            rgb,
            0,
        )
        rectangle_marks(c, letter, coordinates, 0.284, rgb)
        c.text(
            f"Adjacent stamped label {letter}",
            letter,
            (point[0], point[1] - 0.39),
            0.289,
            0.20,
        )


def session(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    def make(capture: Capture, noise: bool) -> Chart:
        role, mode = role_for(capture.variant, capture.view.id)
        c = Chart((0, 0), 10)
        chart_marks(c)
        if role == 2:
            shelf(c, layout["states"][mode])
        else:
            flap(c, layout["states"][mode], spare=role == 3)
        if noise:
            c.rod(
                "Leather-handled drawer tool",
                (-3.23, 2.68),
                (-1.64, 2.85),
                0.28,
                0.11,
                BLUE,
            )
            c.rod("Visible steel shaft", (-1.52, 2.86), (-0.61, 2.92), 0.13, 0.11, IRON)
            c.box("Washer tin", (3.47, -2.68), (0.62, 0.58, 0.22), 0.08, CREAM)
            c.disc("Loose securing ring", (2.69, -2.63), 0.14, 0.12, 0.06, IRON)
        return c

    return chart_session(layout, request, preset, make)
