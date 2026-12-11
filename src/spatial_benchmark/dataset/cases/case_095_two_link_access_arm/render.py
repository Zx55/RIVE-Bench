"""Construct local 3D inspection fixtures of the arm, key and continuous shelf."""

from spatial_benchmark.dataset.authoring.spec import (
    Capture,
    CaptureSession,
    Record,
    RenderRequest,
)
from spatial_benchmark.dataset.authoring.survey_chart import Chart, chart_session
from spatial_benchmark.dataset.case import RenderPreset

from .layout import GRID_MM, role_for

STEEL = (138, 156, 166)
IRON = (70, 83, 90)
BRASS = (216, 157, 56)
WOOD = (169, 125, 88)
BLUE = (50, 151, 197)
MINT = (62, 155, 120)
RED = (180, 71, 57)
WHITE = (238, 219, 167)
PAINT = (RED, BRASS, BLUE, MINT)
PIVOT = (-3.36, -0.30)


def frame(c: Chart) -> None:
    c.box("Fitted inspection bed", (0, 0), (10.6, 7.3, 0.20), -0.18, (186, 171, 143))
    for n in range(-4, 5):
        c.rod("Buried inspection grid", (n, -3.5), (n, 3.5), 0.014, -0.069, STEEL)
        c.rod("Buried inspection grid", (-5, n), (5, n), 0.014, -0.069, STEEL)
    for name, point, color in (
        ("origin", (-4.66, -2.64), WHITE),
        ("east", (-2.66, -2.64), BRASS),
        ("north", (-4.66, -0.64), BLUE),
        ("axle", PIVOT, WHITE),
    ):
        c.disc("Fitted gauge bushing", point, 0.18, 0.20, 0.14, IRON)
        c.witness(name, point, color, 0.29, 0.080)
    x, y = PIVOT
    c.rod("Fixed axle-to-chamfer index", (x, y), (x + 1.70, y), 0.042, 0.05, BLUE)
    c.rod("Distinct upright axle index", (x, y), (x, y + 1.3), 0.065, 0.07, BRASS)


def links(c: Chart, state: Record, spare: bool) -> None:
    length = (state["length"] if not spare else 350) / GRID_MM
    for i, (y, color) in enumerate(((1.1, RED), (-0.87, MINT))):
        a, b = (-0.7, y), (-0.7 + length, y)
        c.rod("Rigid equal length shaft", a, b, 0.083, 0.27, color)
        for j, point in enumerate((a, b)):
            c.disc("Joint eye of complete rigid link", point, 0.24, 0.16, 0.22, IRON)
            c.witness(f"bar{i}{j}", point, color, 0.37, 0.091)
    if spare:
        c.disc(
            "Round pin adapter, incompatible with the square shaft",
            (-1.95, 0),
            0.38,
            0.31,
            0.24,
            STEEL,
        )
        c.disc("Round spare stop face", (-1.95, 0), 0.18, 0.08, 0.43, IRON)
    else:
        c.box("Square keyed bar lock", (-1.95, 0), (0.52, 0.76, 0.26), 0.24, STEEL)
        c.box("Square working stem", (-1.95, 0), (0.29, 0.29, 0.14), 0.41, BLUE)
    c.text(
        "Bar storage rail ID",
        "SERVICE" if spare else "ARM",
        (-1.25, 2.3),
        0.14,
        0.29,
        IRON,
    )


def lip(c: Chart, state: Record) -> None:
    y = PIVOT[1] + state["minimum_y"] / GRID_MM
    c.box("Long enclosing elbow guide", (0, y - 0.18), (7.6, 0.36, 0.30), 0.16, IRON)
    for index in range(8):
        x = -3.50 + 0.60 * index
        c.rod(
            "Yellow allowed-side paint stripe",
            (x, y + 0.10),
            (x + 0.19, y + 0.22),
            0.049,
            0.075,
            BRASS,
        )
    c.witness("lip", (PIVOT[0] + 0.4, y), RED, 0.36, 0.086)
    c.disc("Fixed pivot head through elbow guide", PIVOT, 0.154, 0.29, 0.30, IRON)
    c.witness("axle", PIVOT, WHITE, 0.47, 0.079)


def sockets(c: Chart, state: Record) -> None:
    px, py = PIVOT
    c.box(
        "Stamped removable socket test deck", (0, 0.45), (8.7, 4.9, 0.24), 0.024, WOOD
    )
    c.disc("Axle through test deck", PIVOT, 0.18, 0.15, 0.16, IRON)
    c.witness("axle", PIVOT, WHITE, 0.28, 0.080)
    for letter, (x, y), paint in zip("ABCD", state["sockets"], PAINT, strict=True):
        pt = (px + x / GRID_MM, py + y / GRID_MM)
        c.disc("Candidate socket with painted collar", pt, 0.22, 0.20, 0.30, IRON)
        c.witness(letter, pt, paint, 0.46, 0.086)
        c.text(
            "Candidate stamped letter",
            letter,
            (pt[0] + 0.22, pt[1] - 0.35),
            0.15,
            0.24,
            WHITE,
        )


def shelf(c: Chart, state: Record) -> None:
    px, py = PIVOT
    x0, x1, y0, y1 = state["shelf"]
    a = (px + x0 / GRID_MM, py + y0 / GRID_MM)
    b = (px + x1 / GRID_MM, py + y1 / GRID_MM)
    c.box(
        "Hanging shelf section at arm height",
        tuple((x + y) / 2 for x, y in zip(a, b, strict=True)),
        (b[0] - a[0], b[1] - a[1], 0.27),
        0.40,
        STEEL,
    )
    c.rod(
        "Shelf underframe attached to backboard",
        (a[0], b[1]),
        (a[0], 3.15),
        0.093,
        0.33,
        IRON,
    )
    c.rod("Secondary bracket", (b[0], b[1]), (b[0], 3.15), 0.046, 0.34, IRON)
    c.witness("shelf_min", a, BLUE, 0.57, 0.066)
    c.witness("shelf_max", b, RED, 0.57, 0.061)


def session(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    def make(capture: Capture, dressed: bool) -> Chart:
        role, name = role_for(capture.variant, capture.view.id)
        c = Chart((0, 0), 10.45)
        frame(c)
        state = layout["states"][name]
        if role in (1, 5):
            links(c, state, role == 5)
        else:
            {2: lip, 3: sockets, 4: shelf}[role](c, state)
        if dressed:
            c.box("Unused hinge carton", (-2.46, 2.68), (0.83, 0.57, 0.16), 0.18, WOOD)
            c.disc("Drop-in bench cover", (-1.66, -2.23), 0.21, 0.13, 0.16, STEEL)
            c.rod("Unrelated pencil", (3.1, 2.33), (3.72, 2.08), 0.038, 0.05, IRON)
        return c

    return chart_session(layout, request, preset, make)
