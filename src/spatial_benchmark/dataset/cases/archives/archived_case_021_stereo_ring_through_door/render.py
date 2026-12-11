"""Physical high-pier sightings, color-marked doorway and low viewing stations."""

from math import pi

import bpy

from spatial_benchmark.blender import geometry
from spatial_benchmark.blender.optical_survey import (
    AMBER,
    BLUE,
    BONE,
    CHARCOAL,
    PURPLE,
    RUST,
    TEAL,
    Studio,
    begin,
)
from spatial_benchmark.dataset.authoring.spec import (
    CaptureSession,
    Record,
    RenderRequest,
)
from spatial_benchmark.dataset.case import RenderPreset

from .layout import answer

ORANGE = (0.90, 0.19, 0.02)
WOOD = (0.45, 0.26, 0.13)
SLATE = (0.19, 0.25, 0.28)
COLORS = (TEAL, RUST, PURPLE, AMBER)


def face_text(s, label, point, color=BONE, size=0.16):
    s.text(label, point, size, color)
    s.scene.objects[f"Painted {label}"].rotation_euler = (pi / 2, 0, -pi / 2)


def room(s, right):
    s.bench(-1, right, -5, 6)
    s.box(
        "Corridor plaster along side",
        ((right - 1) / 2, 5.88, 1.56),
        (right + 0.9, 0.14, 3.10),
        (0.48, 0.44, 0.37),
    )
    for x in range(1, right, 2):
        s.box(f"Striped storage bin {x}", (x, 5.48, 0.35), (0.61, 0.53, 0.64), WOOD)
        s.box(f"Bin handle {x}", (x, 5.18, 0.57), (0.31, 0.063, 0.043), BONE)
    for j, y in enumerate((-3.8, 4.7)):
        s.box(
            f"Long aisle raised skirting {j}",
            ((right - 1) / 2, y, 0.095),
            (right + 0.9, 0.14, 0.19),
            SLATE,
        )


def doorway(s, w):
    a, b = [v / 1000 for v in w["portal_x"]]
    lo, hi = [v / 1000 for v in w["portal_y"]]
    for name, u, v in (("left", -4.95, lo), ("right", hi, 5.89)):
        s.box(
            f"Opaque {name} jamb",
            ((a + b) / 2, (u + v) / 2, 1.5),
            (b - a, v - u, 3.0),
            WOOD,
        )
        s.box(
            f"Dark jamb cap {name}",
            ((a + b) / 2, (u + v) / 2, 3.015),
            (b - a, v - u, 0.030),
            SLATE,
        )


def torus(s, point, scale):
    bpy.ops.mesh.primitive_torus_add(
        major_segments=48,
        minor_segments=16,
        location=point,
        major_radius=0.244 * scale,
        minor_radius=0.054 * scale,
        rotation=(0, pi / 2, 0),
    )
    obj = bpy.context.object
    obj.name = "Same orange ring"
    obj.data.materials.append(s.surface(ORANGE, True))


def upper_photo(s: Studio, w: Record, role: int):
    room(s, 11)
    doorway(s, w)
    d, y = [v / 1000 for v in w["ring"]]
    ey = w["high_y"][role - 1] / 1000
    ez = w["lens_z"] / 1000
    rz = w["ring_z"] / 1000
    s.box(
        "Unlit retractable suspension wire",
        (d, y, (rz + 5.4) / 2),
        (0.008, 0.008, 5.4 - rz),
        SLATE,
    )
    torus(s, (d, y, rz), d / 8)
    pane = w["glass_x"] / 1000
    s.box("Ruled pane base rail", (pane, 0.35, 2.46), (0.044, 7.28, 0.068), SLATE)
    s.box("Ruled pane upper rail", (pane, 0.35, 4.08), (0.055, 7.36, 0.071), SLATE)
    for i in range(-3, 5):
        s.box(
            f"Ruled transparent registration {i}",
            (pane, float(i), 3.83),
            (0.027, 0.015, 0.50),
            (0.27, 0.53, 0.56),
        )
        face_text(s, str(i), (pane - 0.04, float(i), 4.17), size=0.18)
    marks = {}
    ends = (-3.0, 1.0) if role == 1 else (-0.5, 4.0)
    for name, val, col in zip(("reg0", "reg1"), ends, (BLUE, AMBER), strict=True):
        p = (pane, val, 3.36)
        s.rod(name, p, 0.088, 0.014, col, wall=True, lit=True)
        marks[name] = p
    s.box(
        "Foreground identification post",
        (0.74, ey - 0.57, 4.98),
        (0.10, 0.16, 0.33),
        WOOD,
    )
    s.box(
        "Camera station tag plate",
        (0.74, ey - 0.57, 4.77),
        (0.13, 0.29, 0.17),
        TEAL if role == 1 else AMBER,
    )
    face_text(s, "L" if role == 1 else "R", (0.65, ey - 0.57, 4.77), size=0.11)
    marks["ring"] = (d, y, rz)
    camera = geometry.perspective((0, ey, ez), (9, ey, ez), 18)
    return camera, marks


def short_plan(s: Studio, w: Record):
    room(s, 5)
    doorway(s, w)
    marks = {}
    for c, y, col in zip("ABCD", w["low_y"], COLORS, strict=True):
        y = y / 1000
        s.plan_label(c, (0.0, y, 0.19), 0.174, col)
        p = (0, y + 0.23, 0.086)
        s.rod(c, p, 0.088, 0.014, col, lit=True)
        marks[c] = p
    for index, (k, y, col) in enumerate(
        zip(("left", "right"), w["high_y"], (TEAL, AMBER), strict=True)
    ):
        y = y / 1000
        s.box(f"Footprint of high pier {k}", (0.0, y, 0.112), (0.43, 0.33, 0.20), SLATE)
        p = (0.0, y, 0.231)
        s.rod(k, p, 0.090, 0.020, col, lit=True)
        marks[k] = p
        s.text("Pier " + ("L" if index == 0 else "R"), (0.38, y, 0.025), 0.177)
    for name, x, y, col in (
        ("x0", 0.0, -3.72, BLUE),
        ("x1", 4.0, -3.72, AMBER),
        ("y0", 4.52, -4.0, BLUE),
        ("y1", 4.52, 5.0, AMBER),
        ("front", 2.96, 0.40, BLUE),
        ("back", 3.04, 3.28, AMBER),
        ("lo", 3.0, w["portal_y"][0] / 1000, TEAL),
        ("hi", 3.0, w["portal_y"][1] / 1000, RUST),
    ):
        p = (x, y, 3.086 if name in {"front", "back", "lo", "hi"} else 0.055)
        s.rod(name, p, 0.082, 0.021, col, lit=True)
        marks[name] = p
    for j in range(-4, 6):
        s.box(
            f"Visible floor ordinate {j}",
            (4.51, j, 0.032),
            (0.16, 0.026, 0.024),
            BONE,
            lit=True,
        )
        s.text(str(j), (4.76, j, 0.046), 0.16)
    for j in range(5):
        s.box(
            f"Visible depth tick {j}",
            (j, -3.76, 0.032),
            (0.027, 0.14, 0.023),
            BONE,
            lit=True,
        )
        s.text(str(j), (j, -4.03, 0.045), 0.16)
    s.text("Lower positions", (0.77, 0.27, 0.045), 0.16)
    s.text("Door", (0.60, 1.87, 0.045), 0.18)
    s.box(
        "Surveyed glass pane footprint",
        (4.0, 0.5, 0.04),
        (0.033, 7.00, 0.06),
        (0.21, 0.37, 0.42),
    )
    s.text("Ruled pane", (3.88, 4.23, 0.047), 0.15)
    return s.plan_camera(2.05, 0.36, 17.15, "Survey of opening and stations"), marks


def fixture(s, w, role):
    if role in (1, 2):
        return upper_photo(s, w, role)
    if role == 3:
        return short_plan(s, w)
    room(s, 6)
    s.box("Loading trolley bed", (1.5, 0.85, 0.35), (1.90, 1.55, 0.169), SLATE)
    s.rod("Unused eye lying on trolley", (1.45, 0.77, 0.51), 0.25, 0.10, ORANGE)
    s.text("TROLLEY STORES", (1.55, 0.77, 0.58), 0.19, BONE)
    for x in (0.68, 2.32):
        for y in (0.26, 1.5):
            s.rod(f"Wheel {x} {y}", (x, y, 0.185), 0.17, 0.13, CHARCOAL, wall=True)
    return s.direct_panel(
        (-0.55, -3.03, 4.94), (1.65, 0.77, 0.82), 5.0, "Unused lifting eye"
    ), {}


def session(
    plan: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    return begin(
        plan,
        request,
        preset,
        fixture,
        {v: answer(w) for v, w in plan["worlds"].items()},
    )
