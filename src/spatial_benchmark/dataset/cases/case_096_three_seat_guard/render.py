"""Make physical screw witness, support and crate inspection benches."""

from math import cos, pi, sin

from spatial_benchmark.dataset.authoring.spec import (
    Capture,
    CaptureSession,
    Record,
    RenderRequest,
)
from spatial_benchmark.dataset.authoring.survey_chart import Chart, chart_session
from spatial_benchmark.dataset.case import RenderPreset

from .layout import GRID_MM, GUIDE_BREAKS, role_for

IRON = (66, 78, 91)
STEEL = (135, 152, 161)
BRASS = (219, 157, 52)
OAK = (164, 116, 77)
IVORY = (240, 223, 177)
RED = (176, 69, 52)
BLUE = (50, 147, 207)
GREEN = (50, 151, 126)
RUST = (192, 99, 58)
COLORS = (RED, BRASS, BLUE, GREEN)
ORIGIN = (-3.2, -2.66)


def back(c: Chart, plan: bool) -> None:
    c.box("Fixed work bay", (0, 0), (10.8, 8.0, 0.22), -0.20, (190, 177, 149))
    for index in range(-5, 6):
        c.rod("Engraved elevation grid", (index, -4), (index, 4), 0.014, -0.083, STEEL)
        c.rod("Engraved horizontal grid", (-5, index), (5, index), 0.014, -0.083, STEEL)
    for name, point, color in (
        ("origin", (-4.6, -2.8), IVORY),
        ("east", (-2.6, -2.8), BRASS),
        ("north", (-4.6, -0.8), BLUE),
        ("base", ORIGIN, IVORY),
    ):
        if name == "base" and plan:
            continue
        c.disc("Matching support survey datum", point, 0.15, 0.20, 0.10, IRON)
        c.witness(name, point, color, 0.25, 0.083)


def modules(c: Chart, state: Record, spare: bool) -> None:
    for index, (x, travel, color, key) in enumerate(
        zip((-2.1, 2.1), state["threads"], (RED, BLUE), ("S", "T"), strict=True)
    ):
        direction = -1 if travel < 0 else 1
        if spare:
            direction *= -1
        z0 = 0.37 if index == 0 else -0.63
        z1 = z0 + direction * abs(travel) / GRID_MM
        c.box("Captive threaded module housing", (x, 0), (2.25, 4.6, 0.31), 0.12, IRON)
        c.box("Thread shaft", (x, 0), (0.36, 3.90, 0.22), 0.29, color)
        for turn in range(16):
            theta = turn * pi / 8
            v = (x + 0.27 * cos(theta), -1.8 + turn * 0.23)
            p = (x + 0.27 * cos(theta + pi / 8 * direction), -1.8 + (turn + 1) * 0.23)
            c.rod("Exposed thread lip", v, p, 0.042, 0.43 + 0.03 * sin(theta), STEEL)
        c.box(
            "Left-facing captive movement gauge",
            (x + 0.62, 0),
            (0.23, 3.4, 0.16),
            0.28,
            STEEL,
        )
        for k, yy, paint in (("idle", z0, BRASS), ("turned", z1, color)):
            c.disc(
                "Index lug of one-step travel", (x + 0.62, yy), 0.13, 0.12, 0.41, STEEL
            )
            c.witness(key + k, (x + 0.62, yy), paint, 0.51, 0.083)
            c.text(
                "Turn datum mark",
                "I" if k == "idle" else "II",
                (x + 0.92, yy),
                0.48,
                0.20,
                IVORY,
            )
        c.box(
            "Rectangular foot of matching module"
            if not spare
            else "Square spare bolt foot",
            (x, -2.25),
            (0.95 if index else 0.65, 0.34, 0.24),
            0.28,
            color,
        )
        c.text(
            "Module fit stamping",
            key if not spare else "R",
            (x, 2.64),
            0.12,
            0.30,
            color,
        )


def fitted(c: Chart, state: Record) -> None:
    for x, r, key, color in zip(
        (-2.1, 2.1), state["rotations"], ("S", "T"), (RED, BLUE), strict=True
    ):
        c.box(
            "Open installed support housing", (x, -1.48), (1.8, 1.15, 0.27), 0.13, IRON
        )
        c.box(
            "Distinct fitted socket foot",
            (x, -1.35),
            (0.95 if key == "T" else 0.65, 0.34, 0.24),
            0.31,
            color,
        )
        c.disc("Actual keyed adjustment wheel", (x, 0.30), 0.72, 0.32, 0.21, STEEL)
        fixed = (x, 0.30)
        end = (x + r * 0.62, 0.91)
        c.witness("turn_" + key, fixed, BRASS, 0.49, 0.096)
        c.witness("arrow_" + key, end, color, 0.49, 0.096)
        c.rod("Installed signed drive arrow", fixed, end, 0.080, 0.34, color)
        c.rod("Arrow chip", end, (end[0], end[1] - 0.30), 0.044, 0.37, color)
        c.rod(
            "Arrow second barb",
            end,
            (end[0] - r * 0.28, end[1] - 0.055),
            0.044,
            0.37,
            color,
        )
        c.text("Wheel neutral index", "I", (x, 0.08), 0.39, 0.19, IVORY)
        c.text("Positive wheel sense", "+", (x + 0.81, 0.14), 0.22, 0.28, color)
        c.text("Negative wheel sense", "−", (x - 0.81, 0.14), 0.22, 0.28, IVORY)
        c.text("Matching slot stamping", key, (x, -0.45), 0.28, 0.32, IVORY)
    c.box(
        "Fixed beam between front supports", (0, -2.19), (6.7, 0.27, 0.31), 0.18, IRON
    )


def risers(c: Chart, state: Record) -> None:
    for x, key, z, color in zip(
        (-2.05, 0.40, 2.72),
        ("S", "T", "rear"),
        [*state["initial"], state["rear"]],
        (RED, BLUE, GREEN),
        strict=True,
    ):
        y = ORIGIN[1] + z / GRID_MM
        c.box(
            "Three distinct rigid supports above the same base",
            (x, (y + ORIGIN[1]) / 2),
            (0.45, y - ORIGIN[1], 0.45),
            0.18,
            color,
        )
        c.disc(
            "Support head centered at guard contact", (x, y), 0.20, 0.20, 0.34, STEEL
        )
        c.witness(key, (x, y), color, 0.50, 0.092)
        c.text("Fitted seat stamp", key, (x + 0.40, y), 0.31, 0.23, IVORY)
    c.rod(
        "Continuous horizontal base rail", ORIGIN, (3.30, ORIGIN[1]), 0.073, 0.29, STEEL
    )


def lanes(c: Chart, state: Record) -> None:
    px, py = ORIGIN
    for key, (x, y), paint in (
        ("s0", (0, 0), RED),
        ("s1", (0, 400), BLUE),
        ("rear", (500, 200), GREEN),
    ):
        pt = (px + x / GRID_MM, py + y / GRID_MM)
        c.disc("Visible floor recess below guard ball", pt, 0.19, 0.21, 0.2, STEEL)
        c.witness(key, pt, paint, 0.33, 0.086)
    for letter, (x, y), color in zip("ABCD", state["lanes"], COLORS, strict=True):
        a = (px + x / GRID_MM, py + y / GRID_MM)
        b = (px + 5.25, a[1])
        c.rod("Independent high-rear entry lane", a, b, 0.072, 0.08, color)
        c.rod(
            "Approach arrow pointing to lower stop",
            a,
            (a[0] + 0.22, a[1] + 0.18),
            0.048,
            0.11,
            color,
        )
        c.rod(
            "Second approach arrow wing",
            a,
            (a[0] + 0.22, a[1] - 0.18),
            0.048,
            0.11,
            color,
        )
        c.box(
            "Crate forward limit at near-facing edge",
            a,
            (0.12, 0.34, 0.21),
            0.19,
            color,
        )
        c.witness(letter, a, color, 0.33, 0.087)
        c.text("Lane stamp", letter, (a[0] - 0.3, a[1] + 0.30), 0.11, 0.23, IRON)
        c.rod(
            "Opposite boundary for fixed crate width",
            (a[0], a[1] + 1.0),
            (b[0], b[1] + 1.0),
            0.033,
            0.075,
            color,
        )
    x0 = px + 3.05
    lane_y = py + state["lanes"][3][1] / GRID_MM
    y0 = lane_y + 0.36
    c.rod(
        "D follower's captive guide bracket",
        (x0, lane_y),
        (x0, y0),
        0.095,
        0.23,
        COLORS[3],
    )
    guide_socket(c, "fitted", (x0, y0), state["guide_seat"])


def guide_socket(c: Chart, name: str, start: tuple[float, float], pitch: int) -> None:
    x, y = start
    end = x + pitch / GRID_MM, y
    c.rod("Rigid keyed two-dowel clamping block", start, end, 0.24, 0.24, IRON)
    for end_name, pt in (("left", start), ("right", end)):
        c.disc("Guide retaining dowel", pt, 0.15, 0.12, 0.38, STEEL)
        c.witness(f"{name}_{end_name}", pt, IVORY, 0.48, 0.067)


def guide_profiles(c: Chart, state: Record) -> None:
    x0 = ORIGIN[0]
    for i, (pitch, lift) in enumerate(state["guide_profiles"]):
        datum = -2.12 + 2.85 * i
        name = f"guide{i}"
        trace = tuple(
            (x0 + x / GRID_MM, datum + rise / GRID_MM)
            for x, rise in zip(GUIDE_BREAKS, (0, lift, 0), strict=True)
        )
        a, peak, b = trace
        shell = (*trace, (b[0], datum - 0.15), (a[0], datum - 0.15))
        c.recess_profile("Solid machined carrier guide", shell, 0.42, 0.32, BRASS)
        c.rod(
            "Carrier saddle level datum", (x0, datum), (2.05, datum), 0.046, 0.31, STEEL
        )
        for tag, pt in zip(("rise", "peak", "flat"), trace, strict=True):
            c.disc("Gauge pin at fixed follower center", pt, 0.108, 0.12, 0.60, IRON)
            c.witness(f"{name}_{tag}", pt, BLUE, 0.68, 0.066)
        c.witness(f"{name}_datum", (x0, datum), IVORY, 0.56, 0.071)
        guide_socket(c, name, (2.75, datum), pitch)
    c.text("Guide start datum label", "PLAN DATUM", (x0, -2.45), 0.07, 0.22, IRON)
    c.text("Longitudinal orientation label", "ENTRY  >", (2.0, -2.45), 0.07, 0.22, IRON)


def tops(c: Chart, state: Record) -> None:
    for index, (letter, height, paint) in enumerate(
        zip("ABCD", state["heights"], COLORS, strict=True)
    ):
        x = -1.90 + 1.60 * index
        h = height / GRID_MM
        c.box(
            "Test crate whose full top edge is horizontal",
            (x, ORIGIN[1] + h / 2),
            (0.97, h, 0.78),
            0.14,
            paint,
        )
        c.rod(
            "Crate upper face edge",
            (x - 0.49, ORIGIN[1] + h),
            (x + 0.49, ORIGIN[1] + h),
            0.041,
            0.61,
            STEEL,
        )
        c.witness(letter, (x, ORIGIN[1] + h), paint, 0.67, 0.086)
        c.text("Crate letter", letter, (x, ORIGIN[1] + h - 0.34), 0.57, 0.29, IVORY)
    c.rod(
        "Shared base of the crate trial trolley",
        ORIGIN,
        (3.55, ORIGIN[1]),
        0.077,
        0.28,
        STEEL,
    )


def session(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    def make(capture: Capture, dressed: bool) -> Chart:
        role, name = role_for(capture.variant, capture.view.id)
        c = Chart((0, 0.32), 11.4, upright=role != 4)
        back(c, role == 4)
        state = layout["states"][name]
        if role in (1, 7):
            modules(c, state, role == 7)
        else:
            {2: fitted, 3: risers, 4: lanes, 5: tops, 6: guide_profiles}[role](c, state)
        if dressed:
            c.box(
                "Unrelated tool stem outside bay",
                (-3.91, 2.18),
                (0.44, 0.91, 0.20),
                0.21,
                OAK,
            )
            c.disc("Loose disconnected ring", (3.86, -1.88), 0.20, 0.17, 0.21, RUST)
            c.rod(
                "Far curved storage handle", (4.1, 1.63), (4.48, 2.02), 0.11, 0.20, IRON
            )
        return c

    return chart_session(layout, request, preset, make)
