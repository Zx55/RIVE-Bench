"""The fitted wand, alternate seat, hard stops and two independent height bands."""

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

from .layout import GRID_MM, role_for

SILVER = (165, 182, 179)
WOOD = (159, 124, 88)
GOLD = (219, 161, 62)
TILE = (180, 173, 151)
IRON = (70, 86, 90)
TEAL = (62, 122, 119)
RED = (175, 74, 61)
BLUE = (34, 147, 185)
WHITE = (243, 220, 154)
ORANGE = (220, 91, 37)
CHARCOAL = (49, 51, 54)
LOW_BLUE = (49, 94, 157)


def backdrop(chart: Chart, reference: Point) -> None:
    chart.box(
        "Survey bench and underlying slab", chart.center, (12, 9, 0.2), -0.17, TILE
    )
    for value in range(-5, 8):
        chart.rod(
            "Groove along datum grid",
            (value, -4),
            (value, 6),
            0.014,
            -0.065,
            (120, 111, 96),
        )
        chart.rod(
            "Groove across datum grid",
            (-5, value),
            (8, value),
            0.014,
            -0.065,
            (120, 111, 96),
        )
    x, y = reference
    for name, p, rgb in (
        ("origin", (x, y), WHITE),
        ("east", (x + 2, y), ORANGE),
        ("north", (x, y + 2), BLUE),
    ):
        chart.disc("Fixed baseline reference pad", p, 0.18, 0.07, 0.02, CHARCOAL)
        chart.witness(name, p, rgb, 0.077, 0.101)


def fitting(chart: Chart, name: str, p: Point, rgb: Rgb, height: float = 0.34) -> None:
    chart.disc(f"Formed metal insert {name}", p, 0.17, 0.12, height - 0.073, SILVER)
    chart.witness(name, p, rgb, height, 0.085)


def underside(chart: Chart, state: Record, spare: bool = False) -> None:
    radius = state["radius"] / GRID_MM
    chart.box(
        "Cabinet behind wand service survey", (1.4, 0), (8.4, 3.5, 0.16), 0.05, WOOD
    )
    chart.rod("Wand body underside", (0, 0), (radius + 0.40, 0), 0.52, 0.24, TEAL)
    chart.disc("Circular spindle bearing", (0, 0), 0.44, 0.12, 0.41, SILVER)
    fitting(chart, "bearing", (0, 0), GOLD, 0.5)
    chart.disc("Solid underside touch shoe", (radius, 0), 0.17, 0.26, 0.51, IRON)
    chart.witness("shoe", (radius, 0), RED, 0.66, 0.080)
    if spare:
        chart.disc("Incompatible circular lock", (1, -0.26), 0.22, 0.11, 0.39, GOLD)
    else:
        chart.box("Rectangular lock lug", (1, -0.27), (0.35, 0.26, 0.12), 0.39, GOLD)
    chart.disc("Secondary blue recess", (1.55, 0.15), 0.13, 0.12, 0.4, BLUE)


def sector(chart: Chart, state: Record) -> None:
    end_angle = 45 if state["short"] else 90
    chart.disc("Machine bolted pivot base", (0, 0), 0.53, 0.17, 0.13, SILVER)
    chart.disc("Ring with named bearing", (0, 0), 0.25, 0.13, 0.29, TEAL)
    chart.rod("Mounted wand cover at first stop", (0, 0), (3.63, 0), 0.53, 0.27, IRON)
    chart.box("Square lock fitted to base", (1, -0.26), (0.35, 0.26, 0.12), 0.41, GOLD)
    chart.disc("Blue mounting recess witness", (1.55, 0.15), 0.13, 0.12, 0.41, BLUE)
    points = [
        (2.60 * cos(radians(a)), 2.60 * sin(radians(a)))
        for a in range(0, end_angle + 1, 5)
    ]
    for lower, upper in zip(points, points[1:], strict=False):
        chart.rod("Confined rotation channel border", lower, upper, 0.068, 0.15, SILVER)
    fitting(chart, "pivot", (0, 0), GOLD, 0.41)
    fitting(chart, "start", points[0], TEAL, 0.59)
    fitting(chart, "stop", points[-1], RED, 0.32)
    chart.text("Fitted initial detent stamp", "I", (2.7, -0.69), 0.03, 0.23)
    chart.text(
        "Last detent stamp", "II", (points[-1][0] + 0.38, points[-1][1]), 0.13, 0.23
    )


def elevations(chart: Chart, state: Record) -> None:
    shoe_low = state["shoe_bottom"] / GRID_MM
    high, low = state["posts"][0][2] / GRID_MM, state["posts"][2][2] / GRID_MM
    chart.box("Guide wall profile", (0, -0.5), (8.4, 0.36, 0.26), 0.03, IRON)
    for name, p, rgb in (
        ("shoe_low", (-0.2, shoe_low), GOLD),
        ("high", (-2.3, high), RED),
        ("low", (2.1, low), LOW_BLUE),
    ):
        x, z = p
        if name == "shoe_low":
            chart.box(
                "End of actual wand visible through the profile port",
                (x, z + 0.21),
                (1.22, 0.42, 0.14),
                0.25,
                TEAL,
            )
        else:
            chart.box(
                "Installed side cap stand",
                (x, z / 2 - 0.22),
                (0.19, z + 0.47, 0.23),
                0.23,
                SILVER,
            )
            chart.box(
                "Colored head plate", (x, z - 0.055), (0.43, 0.11, 0.25), 0.35, rgb
            )
        chart.witness(name, p, rgb, 0.51, 0.083)
        chart.rod(
            "Horizontal sighting datum", (x - 0.63, z), (x + 0.63, z), 0.027, 0.44, IRON
        )


def posts(chart: Chart, state: Record) -> None:
    chart.disc("Bolted deck pivot survey socket", (0, 0), 0.37, 0.1, 0.04, SILVER)
    chart.witness("pivot", (0, 0), GOLD, 0.11, 0.092)
    for i, (x, y, _) in enumerate(state["posts"]):
        point = x / GRID_MM, y / GRID_MM
        letter = "ABCD"[i]
        rgb = LOW_BLUE if letter == "C" else RED
        chart.disc("Surveyed candidate post head", point, 0.17, 0.14, 0.17, rgb)
        chart.witness(letter, point, rgb, 0.28, 0.085)
        dx, dy = {
            "A": (0.60, -0.29),
            "B": (-0.61, 0.56),
            "C": (-0.73, -0.12),
            "D": (0.33, -0.52),
        }[letter]
        label = (point[0] + dx, point[1] + dy)
        leader = (point[0] + dx * 0.77, point[1] + dy * 0.77)
        chart.rod(f"Engraved leader {letter}", point, leader, 0.025, 0.028, CHARCOAL)
        chart.text(f"Stamped option on floor {letter}", letter, label, 0.04, 0.26)


def session(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    def make(capture: Capture, clutter: bool) -> Chart:
        role, state_name = role_for(capture.variant, capture.view.id)
        chart = Chart(
            (1.1, 0.79) if role in (2, 4) else (0, 0), 10.0, upright=role == 3
        )
        backdrop(chart, (-4.55 if role == 3 else -3.55, -2.48))
        world = layout["states"][state_name]
        if role in (1, 5):
            underside(chart, world if role == 1 else {"radius": 395}, spare=role == 5)
        else:
            (sector, elevations, posts)[role - 2](chart, world)
        if clutter:
            for i, (x, y) in enumerate(((-3.85, 1.45), (-3.35, 2.63), (2.45, -2.48))):
                chart.box(
                    f"Packed polishing pad {i}",
                    (x, y),
                    (0.47, 0.61, 0.16),
                    0.13,
                    (WOOD, IRON, TEAL)[i],
                )
                chart.disc(
                    f"Loose flange washer {i}",
                    (x - 0.22, y + 0.1),
                    0.09,
                    0.13,
                    0.31,
                    SILVER,
                )
        return chart

    return chart_session(layout, request, preset, make)
