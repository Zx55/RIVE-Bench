"""Render the stripe in a furnished display aisle with registered close views."""

from math import pi

from spatial_benchmark.blender import geometry
from spatial_benchmark.blender.optical_survey import (
    AMBER,
    BLUE,
    BONE,
    CHARCOAL,
    PURPLE,
    RUST,
    TEAL,
    begin,
)
from spatial_benchmark.dataset.authoring.spec import (
    CaptureSession,
    Record,
    RenderRequest,
)
from spatial_benchmark.dataset.case import RenderPreset

from .layout import answer

WOOD = (0.51, 0.26, 0.13)
METAL = (0.17, 0.22, 0.24)
BADGES = (TEAL, RUST, PURPLE, AMBER)


def wall_text(studio, label, x, y, z, color=BONE, size=0.22):
    studio.text(label, (x, y, z), size, color)
    obj = studio.scene.objects[f"Painted {label}"]
    obj.rotation_euler = (pi / 2, 0, -pi / 2)


def ticks(studio, start, stop, axis, fixed, z):
    for value in range(start, stop + 1):
        if axis == "x":
            studio.box(
                f"Tick X {value}",
                (value, fixed, z),
                (0.022, 0.14, 0.012),
                BONE,
                lit=True,
            )
            studio.text(str(value), (value, fixed - 0.22, z + 0.021), 0.14, CHARCOAL)
        else:
            studio.box(
                f"Tick Y {value}",
                (fixed, value, z),
                (0.14, 0.022, 0.012),
                BONE,
                lit=True,
            )
            studio.text(str(value), (fixed - 0.22, value, z + 0.021), 0.14, CHARCOAL)


def aisle(s, role):
    s.bench(-1, 13 if role in (1, 2) else 6, -4, 8)
    length = 14 if role in (1, 2) else 7
    s.box(
        "Wood panel display wall",
        (length / 2 - 1, 7.92, 1.66),
        (length, 0.13, 3.3),
        WOOD,
    )
    s.box(
        "Low storage cabinet",
        (length / 2 - 1, 7.35, 0.50),
        (length - 1.2, 0.75, 0.96),
        METAL,
    )
    s.box(
        "Cabinet oak counter",
        (length / 2 - 1, 7.35, 1.01),
        (length - 1.1, 0.83, 0.10),
        WOOD,
    )
    for i in range(8 if role in (1, 2) else 3):
        u = 1.8 * i - 0.5
        s.box(f"Cabinet handle {i}", (u, 6.91, 0.67), (0.17, 0.05, 0.039), BONE)
    if s.dressed:
        for i, (x, y) in enumerate(((-0.30, -3.75), (5.8, 6.9), (1.0, 7.2))):
            s.box(f"Folded supplies {i}", (x, y, 0.17), (0.31, 0.36, 0.30), WOOD)


def fixture(s, world, role):
    aisle(s, role)
    mark = {}
    station = world["station"] / 1000
    if role == 1:
        for i, (c, color, depth, r) in enumerate(
            zip("ABCD", BADGES, world["depths"], world["readings"], strict=True)
        ):
            x = depth / 1000
            y = r / 4000 * x
            s.box(
                f"Badge rail support {c}", (x + 0.15, y, 1.10), (0.19, 0.14, 2.2), METAL
            )
            s.box(f"Square marker {c}", (x + 0.071, y, 2.0), (0.11, 0.37, 0.40), color)
            p = (x, y, 2.0)
            s.rod(c, p, 0.113, 0.014, color, wall=True, lit=True)
            wall_text(s, c, x - 0.035, y, 2.23, size=0.133)
            mark[c] = p
        for y, key, color in ((-2, "reg0", BLUE), (2.8, "reg1", AMBER)):
            p = (4, y, 1.53)
            s.rod(key, p, 0.072, 0.018, color, wall=True, lit=True)
            wall_text(s, str(y), 3.98, y, 1.40, size=0.15)
            mark[key] = p
        for y in (-2, -1, 0, 1, 2, 2.8):
            s.box(f"Etched edge {y}", (4, y, 1.53), (0.017, 0.018, 0.22), BONE)
        s.box(
            "Pane's bottom horizontal edge", (4, 0.4, 1.48), (0.028, 5.0, 0.055), METAL
        )
        s.box("Opaque bonded stripe", (4, 0.5, 2.17), (0.04, 0.8, 1.36), CHARCOAL)
        for y in (-2.2, 3.0):
            s.box(f"Pane upright {y}", (4, y, 1.42), (0.06, 0.09, 2.80), METAL)
        camera = geometry.perspective((0, 0, 2), (10, 0, 2), 24)
        return camera, mark
    if role == 2:
        ticks(s, 0, 13, "x", -0.7, 0.024)
        for number, x in enumerate((8.0, 12.0)):
            for offset, color in enumerate(BADGES[number * 2 : number * 2 + 2]):
                y = -0.35 + offset * 0.52
                s.box(
                    f"Fixed rail {number} {offset}",
                    (x, y, 0.17),
                    (0.09, 0.60, 0.29),
                    color,
                )
                p = (x, y, 0.33)
                s.rod(f"Rail {number} {offset}", p, 0.112, 0.016, color, lit=True)
                if offset == 0:
                    mark[f"depth{number}"] = p
        for key, x, color in (("reg0", 6.0, BLUE), ("reg1", 13.0, AMBER)):
            p = (x, -0.77, 0.075)
            s.rod(key, p, 0.105, 0.021, color, lit=True)
            mark[key] = p
        s.text("8", (8, -1.38, 0.03), 0.28)
        s.text("12", (12, -1.38, 0.03), 0.28)
        return s.plan_camera(9.55, -0.17, 8.6, "Rail depths"), mark
    if role == 3:
        ticks(s, -2, 4, "y", -0.43, 0.022)
        for key, y, label in (("first", 0.0, "1"), ("eye", station, "2")):
            p = (0.0, y, 0.086)
            material = BLUE if key == "first" else PURPLE
            s.plan_label(label, p, 0.194, material)
            if key == "eye":
                p = (0, 0.22 + y, 0.060)
                s.rod(key, p, 0.080, 0.015, PURPLE, lit=True)
                mark[key] = p
        s.box("Near face of stripe", (3.99, 0.50, 1.45), (0.020, 0.8, 2.9), CHARCOAL)
        s.box("Far face of stripe", (4.01, 0.50, 1.45), (0.020, 0.8, 2.9), CHARCOAL)
        for y, key, color in ((0.1, "low", TEAL), (0.9, "high", RUST)):
            p = (4.0, y, 2.932)
            s.rod(key, p, 0.083, 0.018, color, lit=True)
            mark[key] = p
        for y, key, color in ((-2.0, "reg0", BLUE), (4.0, "reg1", AMBER)):
            p = (2.35, y, 0.067)
            s.rod(key, p, 0.094, 0.016, color, lit=True)
            mark[key] = p
            s.text(str(int(y)), (2.60, y, 0.057), 0.25)
        for key, x, color in (("x0", 0.0, BLUE), ("x1", 5.0, AMBER)):
            p = (x, -1.5, 0.07)
            s.rod(key, p, 0.091, 0.017, color, lit=True)
            mark[key] = p
        for name, x, y, color in (
            ("front", 3.98, 0.28, BLUE),
            ("back", 4.02, 0.72, AMBER),
        ):
            p = (x, y, 2.97)
            s.rod(name, p, 0.069, 0.015, color, lit=True)
            mark[name] = p
        s.text("Eye sockets", (0.4, 2.4, 0.04), 0.19)
        s.text("Fitted pane", (4.22, 1.56, 0.04), 0.19)
        return s.plan_camera(2.42, 0.86, 11.3, "Second eye and stripe"), mark
    s.box("Removed panel worktable", (3, 1.2, 0.53), (2.9, 1.25, 1.03), WOOD)
    s.box("Uninstalled stripe offcut", (3, 1.2, 1.09), (1.6, 0.29, 0.07), METAL)
    s.text("OFFCUT", (3, 1.22, 1.14), 0.24, BONE)
    return s.direct_panel((0, -4, 4), (3, 1, 1.2), 5.5, "Panel storage"), mark


def session(
    plan: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    answers = {key: answer(item) for key, item in plan["worlds"].items()}
    return begin(plan, request, preset, fixture, answers)
