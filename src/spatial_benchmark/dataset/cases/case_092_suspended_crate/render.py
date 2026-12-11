"""Photograph the slings, crate identity marks and guided wall height references."""

from math import sqrt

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

from .layout import CALIBRATION_MM, GRID_MM, role_for

STEEL = (138, 152, 155)
IRON = (68, 79, 82)
WOOD = (171, 129, 91)
OCHRE = (190, 132, 48)
GOLD = (214, 157, 59)
BASE = (191, 181, 155)
TEAL = (47, 119, 122)
BLUE = (44, 160, 205)
WHITE = (226, 216, 167)
RED = (179, 64, 52)
MARKS = ((188, 63, 53), (196, 140, 40), (56, 126, 176), (61, 154, 119))


def board(chart: Chart) -> None:
    chart.box(
        "Checked workbench or vertical guide wall", (0, 0), (11, 8, 0.22), -0.20, BASE
    )
    for i in range(-5, 6):
        chart.rod("Long scale groove", (i, -4), (i, 4), 0.016, -0.08, STEEL)
        chart.rod("Transverse scale groove", (-5, i), (5, i), 0.016, -0.08, STEEL)
    arm = CALIBRATION_MM / GRID_MM
    for name, p, color in (
        ("origin", (-4.68, -2.8), WHITE),
        ("east", (-4.68 + arm, -2.8), OCHRE),
        ("north", (-4.68, -2.8 + arm), BLUE),
    ):
        chart.disc("Fixed gauge stud", p, 0.17, 0.08, 0.025, IRON)
        chart.witness(name, p, color, 0.075, 0.102)


def fitted_mark(
    chart: Chart, name: str, p: Point, rgb: Rgb, depth: float = 0.43
) -> None:
    chart.disc(f"Solid peg mount {name}", p, 0.12, 0.22, depth - 0.125, STEEL)
    chart.witness(name, p, rgb, depth, 0.074)


def slings(chart: Chart, world: Record, spare: bool = False) -> None:
    chart.box("Rope service lay-out board", (0, 0.15), (8.5, 4.25, 0.20), 0.03, WOOD)
    for i, (y, rgb, square_length) in enumerate(
        zip((1.25, -1.10), (GOLD, TEAL), world["sling_sq"], strict=True)
    ):
        if spare and i == 1:
            continue
        span = 5.40 if spare else sqrt(square_length) / GRID_MM
        start = (-span / 2, y)
        end = (span / 2, y)
        chart.rod(f"Actual taut braided sling {i}", start, end, 0.081, 0.18, rgb)
        for offset in range(30):
            x = -3.65 + offset * 0.25
            if x > 3.70:
                break
            chart.rod(
                "Quarter-grid calibration tick",
                (x, y - 0.39),
                (x, y - 0.31),
                0.025,
                0.135,
                IRON,
            )
        chart.rod(
            "Aluminum sling length guide",
            (-3.70, y - 0.46),
            (3.68, y - 0.46),
            0.06,
            0.12,
            STEEL,
        )
        fitted_mark(chart, f"start{i}", start, RED, 0.29)
        if i == 0 or spare:
            chart.disc("Round brass eye sling clevis", end, 0.19, 0.15, 0.29, GOLD)
        else:
            chart.box("Square teal lifting clevis", end, (0.37, 0.37, 0.15), 0.29, TEAL)
        chart.witness(f"end{i}", end, BLUE, 0.40, 0.084)
    if spare:
        chart.text("Stored service sling tag", "SERVICE SPARE", (0, 0), 0.20, 0.29)


def frame(chart: Chart, world: Record, balancing: bool) -> None:
    chart.box(
        "Conservation crate steel front frame", (0, -0.49), (7.1, 3.9, 0.24), 0.11, IRON
    )
    chart.box(
        "Conservation crate timber door", (0, -0.54), (6.56, 3.15, 0.32), 0.21, WOOD
    )
    for i, ((x, y), color) in enumerate(zip(world["eyes"], (GOLD, TEAL), strict=True)):
        pos = x / GRID_MM, y / GRID_MM
        if i == 0:
            chart.disc("Round chain eye", pos, 0.29, 0.12, 0.47, color)
        else:
            chart.box("Square catch eye", pos, (0.55, 0.46, 0.12), 0.47, color)
        chart.witness(f"eye{i}", pos, color, 0.55, 0.097)
    if balancing:
        chart.box(
            "Balance-setter recessed panel", (0, -0.94), (4.10, 1.73, 0.1), 0.43, STEEL
        )
        chart.text("Calibration header", "BALANCE MARKS", (0, -0.38), 0.53, 0.25)
        for key, symbol, color in (("round", "I", GOLD), ("square", "II", TEAL)):
            x, z = (v / GRID_MM for v in world["candidate_balance"][key])
            fitted_mark(chart, "balance_" + key, (x, z), color, 0.61)
            chart.text("Balance mark cartridge key", symbol, (x, z - 0.40), 0.53, 0.26)
    else:
        for letter, (x, z), color in zip("ABCD", world["tips"], MARKS, strict=True):
            p = x / GRID_MM, z / GRID_MM
            fitted_mark(chart, letter, p, color, 0.501)
            chart.text(
                f"Stamped peg tag {letter}",
                letter,
                (p[0] + 0.31, p[1] - 0.22),
                0.41,
                0.25,
                WHITE,
            )


def trim_hatch(chart: Chart, world: Record) -> None:
    chart.box(
        "Conservation crate steel front frame", (0, -0.49), (7.1, 3.9, 0.24), 0.11, IRON
    )
    chart.box("Trim Hatch", (0, -0.49), (6.55, 3.35, 0.32), 0.21, WOOD)
    for x, key, symbol, color in (
        (-2.50, "round", "I", GOLD),
        (2.50, "square", "II", TEAL),
    ):
        chart.text("Cartridge key", symbol, (x, -1.67), 0.42, 0.27)
        if key == "round":
            chart.disc("Round trim cartridge", (x, -1.00), 0.52, 0.16, 0.48, color)
        else:
            chart.box(
                "Square trim cartridge", (x, -1.00), (0.98, 0.98, 0.16), 0.48, color
            )
        chart.witness("trim_" + key, (x, -1.00), color, 0.67, 0.08)
        chart.text("Stamped equal mass", "5 kg", (x, -0.19), 0.42, 0.25)
        if key == world["fitted_trim"]:
            for side in (-1, 1):
                chart.rod(
                    "Hatch retaining bracket",
                    (x + 0.59 * side, -1.45),
                    (x + 0.59 * side, -0.66),
                    0.09,
                    0.61,
                    IRON,
                )
            chart.rod(
                "Installed hatch retaining bar",
                (x - 0.63, -0.66),
                (x + 0.63, -0.66),
                0.09,
                0.61,
                IRON,
            )
            chart.witness("latch", (x, -0.66), RED, 0.77, 0.085)
            chart.text("Hatch mounted label", "LOCKED", (x, 0.44), 0.42, 0.28)
        else:
            chart.rod(
                "Spare transport holder",
                (x - 0.59, -1.41),
                (x + 0.59, -1.41),
                0.07,
                0.58,
                STEEL,
            )
            chart.text("Unfitted spare label", "SPARE", (x, 0.44), 0.42, 0.28)


def guide_wall(chart: Chart, world: Record) -> None:
    hook_z = 2.95
    rail_z = hook_z - world["drop"] / GRID_MM
    for x in (-3.32, 3.32):
        chart.rod(
            "Planar attitude side guide rail", (x, -2.65), (x, 3.15), 0.23, 0.29, STEEL
        )
        chart.disc("Vertical rail hinge fixing", (x, 2.62), 0.19, 0.13, 0.44, IRON)
    chart.box(
        "Stationary grey rail", (0.15, rail_z - 0.17), (6.8, 0.34, 0.21), 0.28, STEEL
    )
    chart.box("Fixed hoist head", (0, 3.14), (1.28, 0.50, 0.32), 0.27, IRON)
    chart.disc("Gold fixed hook-height mark", (0, hook_z), 0.25, 0.21, 0.46, GOLD)
    chart.witness("hook", (0, hook_z), GOLD, 0.62, 0.095)
    chart.witness("rail", (0, rail_z), TEAL, 0.45, 0.084)
    for i in range(25):
        h = -3.35 + i * 0.25
        chart.rod(
            "Quarter-grid upright witness", (-2.7, h), (-2.52, h), 0.025, 0.54, IRON
        )


def session(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    def make(capture: Capture, clutter: bool) -> Chart:
        role, name = role_for(capture.variant, capture.view.id)
        chart = Chart((0, 0), 10.0, upright=role in (2, 3, 4, 6))
        board(chart)
        world = layout["states"][name]
        if role in (1, 5):
            slings(chart, world, spare=role == 5)
        elif role in (2, 3):
            frame(chart, world, balancing=role == 3)
        elif role == 6:
            trim_hatch(chart, world)
        else:
            guide_wall(chart, world)
        if clutter:
            for i, p in enumerate(((-4.18, 2.47), (4.52, -1.52), (4.48, 2.52))):
                chart.box(
                    f"Staged hand-tool pad or wall bracket {i}",
                    p,
                    (0.55, 0.55, 0.14),
                    0.12,
                    (WOOD, TEAL, STEEL)[i],
                )
                chart.rod(
                    f"Visible bracket support {i}",
                    (p[0] - 0.18, p[1] - 0.05),
                    (p[0] + 0.11, p[1] + 0.13),
                    0.065,
                    0.23,
                    IRON,
                )
        return chart

    return chart_session(layout, request, preset, make)
