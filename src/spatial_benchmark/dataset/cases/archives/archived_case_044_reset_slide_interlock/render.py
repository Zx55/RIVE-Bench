"""Open the passive inspection covers without revealing the final claw positions."""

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

IRON = (75, 86, 95)
STEEL = (162, 174, 175)
WOOD = (174, 132, 94)
TILE = (194, 183, 158)
TEAL = (42, 133, 124)
RUST = (173, 65, 44)
GOLD = (217, 162, 65)
BLUE = (42, 155, 206)
WHITE = (235, 219, 161)
ORANGE = (216, 105, 32)
COVERS = ((156, 100, 87), (186, 152, 92), (91, 116, 149), (93, 140, 115))


def datum(c: Chart) -> None:
    c.box("Machine cabinet background", (0, 0), (11, 8, 0.24), -0.18, TILE)
    for i in range(-5, 6):
        c.rod("Ruler gauge grid", (i, -4), (i, 4), 0.016, -0.048, STEEL)
        c.rod("Ruler gauge grid", (-5, i), (5, i), 0.016, -0.048, STEEL)
    for name, p, paint in (
        ("origin", (-4.51, -2.85), WHITE),
        ("east", (-2.51, -2.85), ORANGE),
        ("north", (-4.51, -0.85), BLUE),
    ):
        c.disc("Fixed cabinet end rivet", p, 0.17, 0.12, 0.04, IRON)
        c.witness(name, p, paint, 0.12, 0.087)


def cut_cam(c: Chart, world: Record) -> None:
    selected = (0, 1.25 if world["high"] else -1.2)
    c.box(
        "Long push handle and brass guard",
        (-1.3, selected[1]),
        (3.8, 0.40, 0.21),
        0.23,
        IRON,
    )
    c.box("Installed horizontal brass cam", selected, (0.48, 0.63, 0.21), 0.42, GOLD)
    c.witness("cam", selected, GOLD, 0.58, 0.085)
    for key, p, paint in (("upper", (1.5, 1.25), TEAL), ("lower", (1.5, -1.2), RUST)):
        c.disc("Follower roller", p, 0.31, 0.18, 0.33, paint)
        c.witness(key, p, paint, 0.52, 0.10)
        c.rod(
            "Constrained follower push line",
            (p[0] - 0.5, p[1]),
            (p[0] + 1.6, p[1]),
            0.06,
            0.21,
            STEEL,
        )
    c.box("Fixed open end bracket", (3.25, 0.0), (0.36, 4.33, 0.30), 0.17, STEEL)


def selector(c: Chart, world: Record, spare: bool = False) -> None:
    direction = -1 if world["reversed"] or spare else 1
    c.box(
        "Open slotted back of the latching housing",
        (0, 0),
        (7.5, 4.56, 0.22),
        0.10,
        IRON,
    )
    c.disc("Pinned central selector rocker", (0.0, 0.25), 0.24, 0.18, 0.35, STEEL)
    c.witness("pivot", (0, 0.25), GOLD, 0.49, 0.096)
    p = (direction * 2.55, 1.12)
    c.rod("Solid brass rocker arm", (0, 0.25), p, 0.22, 0.32, STEEL)
    c.witness("tip", p, TEAL, 0.52, 0.095)
    if spare:
        c.disc("Detached round toe", p, 0.26, 0.19, 0.38, GOLD)
    else:
        c.box("Keyed square working toe", p, (0.37, 0.37, 0.19), 0.38, GOLD)
    for y, paint, key in ((1.1, TEAL, "upper"), (-1.2, RUST, "lower")):
        dest = y if direction > 0 else (-1.2 if y > 0 else 1.1)
        rear = TEAL if dest > 0 else RUST
        c.box(f"Follower end {key}", (-3.0, y), (0.31, 0.34, 0.15), 0.35, paint)
        c.box(f"Rail clevis {key}", (3.05, dest), (0.34, 0.34, 0.15), 0.35, rear)
        c.rod(
            f"Fixed transfer guide {key}",
            (-2.89, y),
            (2.89, dest),
            0.11,
            0.28 if y > 0 else 0.39,
            paint,
        )
    c.text(
        "Stamped travel datum on working case",
        "I",
        (direction * 2.9, 0.79),
        0.35,
        0.24,
        WHITE,
    )


def banks(c: Chart, world: Record) -> None:
    for label, y, paint in (("upper", 1.3, TEAL), ("lower", -1.25, RUST)):
        shift = world[label + "_throw"] / GRID_MM
        x = -1.54
        c.box(f"Visible full {label} rail", (0, y), (7.39, 0.59, 0.20), 0.28, STEEL)
        c.rod("Differently painted guided bar", (-3.3, y), (3.3, y), 0.24, 0.42, paint)
        c.box("Engagement hole bracket", (x, y), (0.32, 0.33, 0.12), 0.51, GOLD)
        c.witness(label + "_start", (x, y), GOLD, 0.59, 0.075)
        c.witness(label + "_stop", (x + shift, y), paint, 0.60, 0.075)
        c.text("Start index", "I", (x, y + 0.55), 0.19, 0.22)
        c.text("Stop index", "II", (x + shift, y + 0.55), 0.19, 0.22)


def seated(c: Chart, world: Record) -> None:
    for i, (letter, claws) in enumerate(zip("ABCD", world["covers"], strict=True)):
        y = 2.18 - i * 1.45
        c.box(
            f"Closed cover plate {letter}", (0, y), (6.56, 0.95, 0.29), 0.23, COVERS[i]
        )
        c.text("Raised letter on cover", letter, (-2.78, y), 0.439, 0.32, WHITE)
        for j, (upper, value) in enumerate(claws):
            x = -1.37 + j * 2.94
            moved = x + value / GRID_MM
            suffix = f"{letter}{j}"
            c.box(
                "Machined cover lifting flange",
                (x, y - 0.16),
                (0.30, 0.40, 0.21),
                0.33,
                GOLD,
            )
            c.witness("tab" + suffix, (x, y - 0.24), GOLD, 0.482, 0.074)
            paint = TEAL if upper else RUST
            c.box(
                "Retaining claw mounted across the flange",
                (moved, y + 0.08),
                (0.32, 0.38, 0.16),
                0.43,
                paint,
            )
            c.witness("claw" + suffix, (moved, y + 0.20), paint, 0.535, 0.072)


def session(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    def make(capture: Capture, noise: bool) -> Chart:
        role, variant = role_for(capture.variant, capture.view.id)
        chart = Chart((0, 0), 10.1, upright=role == 1)
        datum(chart)
        world = layout["states"][variant]
        if role in (2, 5):
            selector(chart, world, spare=role == 5)
        else:
            {1: cut_cam, 3: banks, 4: seated}[role](chart, world)
        if noise:
            chart.box(
                "Old carpenter's bracket", (-4.22, 2.35), (0.72, 0.65, 0.16), 0.12, WOOD
            )
            chart.rod(
                "Detached handle lying beside case",
                (3.8, -2.3),
                (4.38, -1.98),
                0.12,
                0.18,
                IRON,
            )
            chart.disc("Unrelated service washer", (4.28, 2.45), 0.16, 0.1, 0.12, GOLD)
        return chart

    return chart_session(layout, request, preset, make)
