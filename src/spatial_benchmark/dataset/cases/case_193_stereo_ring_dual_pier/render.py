"""Pinhole sighting galleries, a near-door survey and stationary extra fixture."""

from math import cos, pi, sin

import bpy
from bpy.types import Material, Object

from spatial_benchmark.blender import geometry
from spatial_benchmark.blender.optical_survey import (
    AMBER,
    BLUE,
    BONE,
    CHARCOAL,
    PURPLE,
    RUST,
    TEAL,
    P3,
    RGB,
    Studio,
    begin,
)
from spatial_benchmark.dataset.authoring.spec import (
    CaptureSession,
    Record,
    RenderRequest,
)
from spatial_benchmark.dataset.case import RenderPreset

from .layout import PLAN_X, PLAN_Y, RULER_PIER, SCALE_XY, UNIT, answer

ORANGE = (0.88, 0.28, 0.042)
WIRE = (0.074, 0.101, 0.111)
TIMBER = (0.39, 0.26, 0.17)
WALL = (0.49, 0.45, 0.35)
STEEL = (0.18, 0.28, 0.31)
PLASTER = (0.40, 0.44, 0.42)
PANE = (0.18, 0.42, 0.47)
OPTION_COLORS = (TEAL, RUST, PURPLE, AMBER)
Marks = dict[str, P3]


def wall_text(s: Studio, text: str, point: P3, size: float, color: RGB = BONE) -> None:
    s.text(text, point, size, color)
    word = max(
        (ob for ob in s.scene.objects if ob.type == "FONT" and ob.data.body == text),
        key=lambda ob: ob.name,
    )
    word.rotation_euler = (pi / 2, 0, -pi / 2)


def plan_text(s: Studio, text: str, point: P3, size: float) -> None:
    s.text(text, point, size, CHARCOAL)
    word = max(
        (ob for ob in s.scene.objects if ob.type == "FONT" and ob.data.body == text),
        key=lambda ob: ob.name,
    )
    word.rotation_euler.z = pi / 2


def mesh(
    s: Studio,
    name: str,
    vertices: list[P3],
    faces: list[tuple[int, ...]],
    material: Material,
) -> Object:
    shape = bpy.data.meshes.new(name)
    shape.from_pydata(vertices, [], faces)
    obj = bpy.data.objects.new(name, shape)
    s.scene.collection.objects.link(obj)
    obj.data.materials.append(material)
    return obj


def suspended(s: Studio, w: Record) -> tuple[Object, Object]:
    x, y, z = (v / UNIT for v in w["ring"])
    scale = x / 8
    vertices = []
    for radius in (0.30, 0.21):
        for n in range(96):
            theta = 2 * pi * n / 96
            vertices.append(
                (x, y + scale * radius * cos(theta), z + scale * radius * sin(theta))
            )
    faces = [(n, (n + 1) % 96, 96 + (n + 1) % 96, 96 + n) for n in range(96)]
    ring = mesh(
        s, "Actual orange annular plate", vertices, faces, s.surface(ORANGE, True)
    )

    radius = 0.006 * scale
    ring_top = z + 0.278 * scale
    vertices = [
        (x, y - radius, ring_top),
        (x, y + radius, ring_top),
        (x, y + radius, 9.50),
        (x, y - radius, 9.50),
    ]
    wire = mesh(
        s, "Actual suspension ribbon", vertices, [(0, 1, 2, 3)], s.surface(WIRE, True)
    )
    return ring, wire


def doorway(s: Studio, w: Record, *, lit: bool = False) -> None:
    a, b = (v / UNIT for v in w["portal_x"])
    lo, hi = (v / UNIT for v in w["portal_y"])
    cap = w["screen_height"] / UNIT
    for name, low, high in (("lower", -4.95, lo), ("upper", hi, 5.89)):
        s.box(
            f"Opaque {name} jamb",
            ((a + b) / 2, (low + high) / 2, (cap - 0.028) / 2),
            (b - a, high - low, cap - 0.028),
            WALL,
            lit=lit,
        )
        s.box(
            f"Opaque {name} cap",
            ((a + b) / 2, (low + high) / 2, cap - 0.014),
            (b - a, high - low, 0.028),
            STEEL,
            lit=lit,
        )


def fixed_alcove(s: Studio) -> None:
    # Direct unshadowed finishes keep the background fixed under an unmeasured
    # change in the ring's size and position.
    s.box(
        "Stationary rear alcove", (11.20, 0, 4.65), (0.2, 18.7, 9.22), PLASTER, lit=True
    )
    s.box(
        "Stationary trim rail",
        (11.05, 0, 4.72),
        (0.13, 17.0, 0.093),
        (0.28, 0.37, 0.37),
        lit=True,
    )
    s.box(
        "Stationary wall stripe",
        (11.04, 0, 5.65),
        (0.12, 17.0, 0.32),
        (0.47, 0.53, 0.49),
        lit=True,
    )
    for y in (-6.20, 6.24):
        s.box(
            f"Closed upper cupboard {y}",
            (10.96, y, 3.6),
            (0.20, 0.92, 1.23),
            (0.36, 0.40, 0.37),
            lit=True,
        )
        s.box(
            f"Flush cupboard grip {y}",
            (10.84, y + 0.30, 3.80),
            (0.031, 0.15, 0.052),
            BONE,
            lit=True,
        )


def upper(s: Studio, w: Record, role: int) -> tuple[Object, Marks]:
    # This optical recording uses even direct fill, so a denoiser can only
    # introduce approximation artifacts beyond the true projected edges.
    s.scene.cycles.use_denoising = False
    fixed_alcove(s)
    doorway(s, w, lit=True)
    suspended(s, w)
    ey = w["high_y"][role - 1] / UNIT
    ez = w["lens_z"] / UNIT
    pane = w["glass_x"] / UNIT
    s.box("Low pane frame", (pane, 0.50, 2.445), (0.044, 11.2, 0.051), STEEL, lit=True)
    s.box("High pane frame", (pane, 0.50, 4.092), (0.045, 11.2, 0.063), STEEL, lit=True)
    for i in range(-5, 7):
        s.box(
            f"Ruled glass tick {i}",
            (pane, float(i), 3.889),
            (0.024, 0.018, 0.404),
            PANE,
            lit=True,
        )
        wall_text(s, str(i), (pane - 0.037, float(i), 4.23), 0.15, CHARCOAL)
    marks: Marks = {}
    for name, y, shade in zip(
        ("reg0", "reg1"), RULER_PIER[role - 1], (BLUE, AMBER), strict=True
    ):
        p = (pane, float(y), 3.55)
        s.rod(name, p, 0.074, 0.018, shade, wall=True, lit=True)
        marks[name] = p
    s.box(
        "High pier calibration plaque",
        (0.97, ey - 0.68, ez + 0.25),
        (0.086, 0.27, 0.14),
        TEAL if role == 1 else RUST,
        lit=True,
    )
    wall_text(s, "L" if role == 1 else "R", (0.916, ey - 0.68, ez + 0.25), 0.108)
    marks["ring"] = tuple(v / UNIT for v in w["ring"])
    return geometry.perspective((0, ey, ez), (9, ey, ez), 18), marks


def marker(
    s: Studio, m: Marks, key: str, p: P3, shade: RGB, radius: float = 0.059
) -> None:
    s.rod(key, p, radius, 0.016, shade, lit=True)
    m[key] = p


def near_plan(s: Studio, w: Record) -> tuple[Object, Marks]:
    s.bench(-1, 12, -5, 6)
    doorway(s, w)
    # The overhead observation measures the fixed near-door fixtures under
    # isolated fill. Keep the hidden rig present for primary camera clipping.
    for actor in suspended(s, w):
        actor.visible_shadow = False
        actor.visible_diffuse = False
        actor.visible_glossy = False
        actor.visible_transmission = False
    m: Marks = {}
    for c, q, shade in zip("ABCD", w["low_y"], OPTION_COLORS, strict=True):
        y = q / UNIT
        marker(s, m, c, (0.0, y, 0.083), shade, 0.105)
        plan_text(s, c, (0.34, y, 0.048), 0.23)
    for name, q, shade in zip(
        ("left", "right"), w["high_y"], (TEAL, RUST), strict=True
    ):
        y = q / UNIT
        s.box(
            f"Painted high pier footprint {name}",
            (0.0, y, 0.142),
            (0.26, 0.28, 0.24),
            STEEL,
        )
        marker(s, m, name, (0.0, y, 0.271), shade, 0.071)
        plan_text(s, "Pier L" if name == "left" else "Pier R", (0.47, y, 0.064), 0.175)
    lo, hi = (v / UNIT for v in w["portal_y"])
    front, back = (v / UNIT for v in w["portal_x"])
    marker(s, m, "front", (front, -2.1, 3.059), BLUE, 0.054)
    marker(s, m, "back", (back, 3.57, 3.059), AMBER, 0.054)
    marker(s, m, "lo", ((front + back) / 2, lo, 3.061), TEAL, 0.060)
    marker(s, m, "hi", ((front + back) / 2, hi, 3.061), RUST, 0.060)
    s.box(
        "Fixed square-on pane sill",
        (4.0, 0.33, 0.044),
        (0.034, 10.1, 0.061),
        PANE,
        lit=True,
    )
    plan_text(s, "Open doorway", (2.59, (lo + hi) / 2, 0.056), 0.145)
    plan_text(s, "Ruled pane", (3.77, 4.71, 0.052), 0.144)
    s.box(
        "Fixed eye-position rail",
        (0.0, 0.43, 0.024),
        (0.028, 9.23, 0.019),
        CHARCOAL,
        lit=True,
    )
    for key, x, y, shade in (
        ("x0", 0.0, -4.17, BLUE),
        ("x1", 4.0, -4.17, AMBER),
        ("y0", 3.30, -4.0, BLUE),
        ("y1", 3.30, 5.0, AMBER),
    ):
        marker(s, m, key, (x, y, 0.075), shade, 0.073)
    for i in range(-4, 6):
        s.box(
            f"Lateral survey tick {i}",
            (3.39, float(i), 0.027),
            (0.098, 0.017, 0.012),
            BONE,
            lit=True,
        )
        plan_text(s, str(i), (3.61, float(i), 0.046), 0.13)
    for i in range(5):
        s.box(
            f"Forward survey tick {i}",
            (float(i), -4.34, 0.028),
            (0.018, 0.097, 0.013),
            BONE,
            lit=True,
        )
        plan_text(s, str(i), (float(i) - 0.09, -4.54, 0.046), 0.129)
    if s.dressed:
        s.box(
            "Neat wall cabinet beside the viewing rail",
            (0.73, 5.22, 0.43),
            (0.86, 0.39, 0.83),
            TIMBER,
        )
        s.box("Cabinet face handle", (0.73, 4.99, 0.53), (0.25, 0.035, 0.044), BONE)
    camera = s.plan_camera(
        PLAN_X, PLAN_Y, SCALE_XY, "Survey of fixed piers and opening"
    )
    camera.rotation_euler.z = pi / 2
    return camera, m


def trolley(s: Studio) -> tuple[Object, Marks]:
    s.bench(-1, 5, -2, 4)
    s.box("Stored trolley", (2.30, 1.00, 0.42), (1.85, 1.25, 0.15), STEEL)
    s.box(
        "Mounted unlabeled orange solid hub",
        (2.32, 0.98, 0.50),
        (0.31, 0.34, 0.09),
        ORANGE,
    )
    for x in (1.48, 3.13):
        for y in (0.49, 1.51):
            s.rod(
                f"Trolley wheel {x} {y}", (x, y, 0.24), 0.21, 0.12, CHARCOAL, wall=True
            )
    s.text("TROLLEY STORES", (2.23, 0.59, 0.505), 0.165, BONE)
    return s.direct_panel(
        (-0.48, -2.6, 4.36), (2.32, 0.96, 0.62), 4.9, "Stored attachment"
    ), {}


def fixture(s: Studio, w: Record, role: int) -> tuple[Object, Marks]:
    if role in (1, 2):
        return upper(s, w, role)
    if role == 3:
        return near_plan(s, w)
    return trolley(s)


def session(
    plan: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    worlds = plan["worlds"]
    keys = {name: answer(worlds[name]) for name in ("base", "twin")}
    return begin(plan, request, preset, fixture, keys)
