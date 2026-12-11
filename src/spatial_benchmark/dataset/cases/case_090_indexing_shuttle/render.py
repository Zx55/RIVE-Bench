"""Photograph the plate, key stops, compound slide and fixed tip bridge."""

from math import cos, radians, sin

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

from .layout import role_for

TIMBER = (183, 144, 105)
FLOOR = (194, 184, 164)
GRID = (140, 132, 121)
IRON = (91, 104, 116)
STEEL = (183, 187, 185)
TEAL = (44, 119, 125)
RUST = (154, 61, 50)
GOLD = (209, 145, 49)
AZURE = (41, 158, 211)
ORANGE = (215, 106, 36)
RED = (172, 55, 48)
WHITE = (231, 213, 171)
HOLE = (118, 55, 28)
DARK = (61, 51, 45)
MARKS = ((195, 65, 56), (197, 145, 42), (61, 124, 182), (55, 147, 119))


def floor(chart: Chart) -> None:
    chart.box("Squared working surface", (1.2, 1), (14, 10, 0.22), -0.2, FLOOR)
    for i in range(-5, 9):
        chart.rod(f"Lengthwise grout {i}", (i, -4), (i, 6), 0.018, -0.082, GRID)
    for i in range(-4, 7):
        chart.rod(f"Crosswise grout {i}", (-5, i), (8, i), 0.018, -0.082, GRID)


def references(chart: Chart, origin: Point) -> None:
    """Use a white triangle bracket and two contrasting installation studs."""
    x, y = origin
    for name, (dx, dy), rgb in (
        ("origin", (0, 0), WHITE),
        ("east", (2, 0), ORANGE),
        ("north", (0, 2), AZURE),
    ):
        p = x + dx, y + dy
        chart.disc(f"Fixed serrated socket {name}", p, 0.17, 0.07, 0.025, DARK)
        chart.witness(name, p, rgb, 0.072, 0.105)


def key_mark(chart: Chart, mark: str, point: Point, rgb: Rgb, z: float = 0.46) -> None:
    chart.disc(f"Workshop fitting {mark}", point, 0.17, 0.12, z - 0.08, STEEL)
    chart.witness(mark, point, rgb, z, 0.09)


def plate(chart: Chart, state: Record) -> None:
    import bpy

    chart.box("Silver slot inspection table", (0, 0), (6.2, 4.8, 0.2), 0.07, TIMBER)
    chart.box(
        "Rust liner behind all empty square bores",
        (0, 0),
        (5.34, 4.74, 0.009),
        0.178,
        HOLE,
        0,
    ).data.materials[0] = chart.surface("Rust liner", HOLE, "emission")
    surface = chart.box(
        "Perforated steel index plate", (0, 0), (5.4, 4.8, 0.19), 0.23, IRON
    )
    for i, value in enumerate(state["holes"]):
        p = tuple(value)
        cutter = chart.box(
            f"Cutting bore {i}", p, (0.7333, 0.7333, 1.0), 0.18, STEEL, 0
        )
        cut = surface.modifiers.new(f"Through bore {i}", "BOOLEAN")
        cut.object = cutter
        bpy.context.view_layer.objects.active = surface
        bpy.ops.object.modifier_apply(modifier=cut.name)
        bpy.data.objects.remove(cutter, do_unlink=True)
        chart.markers[f"hole{i}"] = {"point": p, "height": 0.18, "rgb": HOLE}
    references(chart, (-4.45, -2.92))
    key_mark(chart, "load_key", (0, 0), GOLD)
    chart.box("Square rusty load key", (1, 0), (0.28, 0.28, 0.12), 0.42, RUST)


def stop_channel(
    chart: Chart, pivot: Point, radius: float, lo: int, hi: int, height: float
) -> None:
    points = [
        (pivot[0] + radius * cos(radians(a)), pivot[1] + radius * sin(radians(a)))
        for a in range(lo, hi + 1, 5)
    ]
    for index, (start, end) in enumerate(zip(points, points[1:], strict=False)):
        chart.rod(
            f"Enclosed quarter-turn guide {index}", start, end, 0.06, height, DARK
        )


def loading(chart: Chart, state: Record) -> None:
    chart.disc("Floor mounted loading ring", (0, 0), 2.4, 0.2, 0.05, IRON)
    chart.disc("Spinning loading face", (0, 0), 2.13, 0.16, 0.32, STEEL)
    chart.disc("Circular loading pivot", (0, 0), 0.26, 0.1, 0.45, GOLD)
    chart.box("Square rusty load key", (1, 0), (0.29, 0.27, 0.12), 0.48, RUST)
    chart.rod("Rust loading stop rail", (0, 0), (2, 0), 0.09, 0.469, TEAL)
    stop = (0, 2 if state["loading_ccw"] else -2)
    low, high = (0, 90) if state["loading_ccw"] else (-90, 0)
    stop_channel(chart, (0, 0), 1.78, low, high, 0.44)
    for name, point, color in (
        ("pivot", (0, 0), GOLD),
        ("start", (2, 0), TEAL),
        ("stop", stop, RED),
    ):
        key_mark(chart, name, point, color, 0.56)
    chart.text("Start detent tag", "I", (2.3, 0.38), 0.49, 0.22)
    chart.text("End detent tag", "II", (stop[0] + 0.37, stop[1]), 0.47, 0.22)
    references(chart, (-4.45, -2.92))


def cross_slide(chart: Chart, state: Record) -> None:
    start = (0, 0)
    sx, sy = state["slide"]
    qx, qy = state["pivot"]
    slide = sx, sy
    pivot = (qx, qy)
    chart.box("Machined sliding table", (2.75, 1.5), (7.3, 6.9, 0.18), 0.2, IRON)
    chart.disc("Second ring encloses the yaw lock", pivot, 1.55, 0.18, 0.24, STEEL)
    for separation in (-0.38, 0.38):
        chart.rod(
            "Fixed X-slide guide",
            (-0.65, separation),
            (sx + 0.55, separation),
            0.14,
            0.39,
            STEEL,
        )
        chart.rod(
            "Cross carriage constrained Y guide",
            (sx + separation, -0.15),
            (sx + separation, sy + 0.35),
            0.13,
            0.45,
            GOLD,
        )
    key_mark(chart, "slide_start", start, TEAL, 0.59)
    key_mark(chart, "slide_end", slide, ORANGE, 0.59)
    key_mark(chart, "pivot", pivot, GOLD, 0.59)
    stop_channel(chart, pivot, 1.08, 0, 90, 0.50)
    output_start = (qx, qy + 1)
    stop = (qx + 1, qy)
    key_mark(chart, "start", output_start, TEAL, 0.59)
    key_mark(chart, "stop", stop, RED, 0.59)
    chart.text("Arrival mark", "II", (sx - 0.47, sy + 0.25), 0.55, 0.20)
    chart.text("Test table initial mark", "I", (qx + 0.32, qy + 1.02), 0.55, 0.20)
    chart.text("Test table end mark", "II", (qx + 0.94, qy + 0.36), 0.55, 0.20)
    references(chart, (-2.75, -2.15))


def bridge(chart: Chart, state: Record) -> None:
    chart.box(
        "Opaque tester spanning old fixture",
        (4.1, 1.93),
        (5.25, 5.5, 0.30),
        0.20,
        STEEL,
    )
    for letter, rgb, value in zip("ABCD", MARKS, state["tips"], strict=True):
        p = tuple(value)
        key_mark(chart, letter, p, rgb)
        chart.text(
            f"Stamped tip {letter}", letter, (p[0] + 0.31, p[1] + 0.26), 0.365, 0.19
        )
    references(chart, (-2.75, -2.15))
    chart.box(
        "Bridge fastener spine at rear", (4.15, -0.37), (5.1, 0.18, 0.16), 0.37, IRON
    )


def spare(chart: Chart, _state: Record) -> None:
    chart.box("Portable workshop bench", (0, 0), (7.8, 5.8, 0.20), 0.2, TIMBER)
    chart.disc("Spare round boss without slide feet", (-0.5, 0), 1.75, 0.23, 0.38, IRON)
    chart.disc("Spare bearing", (-0.5, 0), 0.53, 0.39, 0.62, GOLD)
    chart.box("Mirror handed removable key", (-1.8, 0), (0.34, 0.27, 0.16), 0.52, RUST)
    for i in range(3):
        h = -0.8 + 0.55 * i
        chart.disc(f"Spare screws {i}", (2.9, h), 0.11, 0.19, 0.54, STEEL)


def props(chart: Chart, role: int) -> None:
    for i in range(3):
        x = chart.center[0] - 4.45
        y = -1.7 + i * 1.12
        chart.box(
            f"Cloth or tray {i}",
            (x, y),
            (0.56, 0.48, 0.12),
            0.09,
            (TIMBER, TEAL, WHITE)[i],
        )
        if role in (1, 2, 5):
            chart.rod(
                f"Loose metal handle {i}",
                (x - 0.18, y + 0.11),
                (x + 0.31, y + 0.18),
                0.08,
                0.24,
                STEEL,
            )


def session(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    def make(capture: Capture, clutter: bool) -> Chart:
        role, variant = role_for(capture.variant, capture.view.id)
        at = (2.1, 1.1) if role in (3, 4) else (0.0, 0.0)
        chart = Chart(at, 10.4)
        floor(chart)
        draw = (plate, loading, cross_slide, bridge, spare)[role - 1]
        draw(chart, layout["states"][variant])
        if clutter:
            props(chart, role)
        return chart

    return chart_session(layout, request, preset, make)
