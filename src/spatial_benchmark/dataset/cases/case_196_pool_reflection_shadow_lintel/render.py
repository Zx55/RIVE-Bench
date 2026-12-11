"""Actual specular pool and sun shadow, with native apertures in three dimensions."""

from math import pi

import bpy
from mathutils import Vector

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

from .layout import answer, point

WOOD = (0.43, 0.26, 0.16)
METAL = (0.15, 0.23, 0.28)
IVORY = (0.58, 0.60, 0.51)
ORANGE = (0.91, 0.24, 0.044)
KEYS = (TEAL, RUST, PURPLE, AMBER)


def paper(s, text, p, col=BONE, size=0.21, vertical=False):
    s.text(text, p, size, col)
    if vertical:
        s.scene.objects[f"Painted {text}"].rotation_euler = (pi / 2, 0, -pi / 2)


def light_pool(s):
    material = bpy.data.materials.new("Level reflective water surface")
    material.use_nodes = True
    tree = material.node_tree
    tree.nodes.clear()
    glossy = tree.nodes.new("ShaderNodeBsdfGlossy")
    glossy.inputs["Roughness"].default_value = 0
    glossy.inputs["Color"].default_value = (0.63, 0.83, 0.96, 1)
    output = tree.nodes.new("ShaderNodeOutputMaterial")
    tree.links.new(glossy.outputs[0], output.inputs[0])
    geometry.block(
        "Calm reflecting pool", (3.32, 0, -0.019), (6.08, 2.85, 0.038), material
    )


def room(s, x1):
    s.bench(-1, x1, -5, 6)
    for y in (-1.83, 1.83):
        for i in range(x1):
            s.box(
                f"Wooden pool plank {y} {i}",
                (0.5 + i, y, 0.086),
                (0.96, 0.38, 0.15),
                WOOD,
            )
    s.box(
        "Slate side partition",
        ((x1 - 1) / 2, 5.27, 1.70),
        (x1 + 0.96, 0.15, 3.43),
        (0.43, 0.49, 0.46),
    )
    for i in range(4):
        s.box(
            f"Storage cabinet {i}",
            (1.21 + i * 0.79, 4.84, 0.68),
            (0.69, 0.53, 1.3),
            WOOD,
        )


def panel(s, name, faces, windows):
    va, vb = [t / 1000 for t in faces]
    xx = (va + vb) / 2
    dz = vb - va
    ys = [-4.36, *[a / 1000 for w in windows for a in w[:2]], 4.45]
    top = 3.67
    bottom = 1.82
    for i, (a, b) in enumerate(zip(ys, ys[1:])):
        inner = next(
            (w for w in windows if a == w[0] / 1000 and b == w[1] / 1000), None
        )
        zs = (
            [(bottom, top)]
            if inner is None
            else [(bottom, inner[2] / 1000), (inner[3] / 1000, top)]
        )
        for j, (lo, hi) in enumerate(zs):
            s.box(
                f"{name} screen zone {i} course {j}",
                (xx, (a + b) / 2, (lo + hi) / 2),
                (dz, b - a, hi - lo),
                WOOD if name == "near" else METAL,
            )
    for y in (-4.30, 4.38):
        s.box(
            f"{name} screen overhead support {y}",
            (xx, y, 3.96),
            (0.19, 0.13, 0.63),
            METAL,
        )


def water_photo(s, w):
    room(s, 11)
    light_pool(s)
    s.scene.cycles.glossy_bounces = 4
    s.scene.cycles.max_bounces = 6
    for i, name in enumerate(("near", "far")):
        panel(s, name, w["panels"][i], w["windows"][:1] if i == 0 else w["windows"][1:])
    x, z = [float(v / 1000) for v in point(w)]
    s.box("Orange pendant body", (x, 0, z), (0.24, 0.34, 0.24), ORANGE, lit=True)
    s.box("Pendant thread above fixture", (x, 0, z + 0.93), (0.018, 0.018, 1.85), METAL)
    marks = {"reflection": (x, 0, -z)}
    for y in (-0.43, 0.43):
        for key, q, color in (
            ("near", 2.65, BLUE),
            ("center", 3.2, TEAL),
            ("far", 3.75, AMBER),
        ):
            p = (q, y, 0.021)
            s.rod(f"{key} measuring buoy {y}", p, 0.066, 0.018, color, lit=True)
            s.text(f"{q:g}", (q, y + (0.16 if y > 0 else -0.16), 0.035), 0.14, BONE)
            if y > 0:
                marks[key] = p
    s.box("Pool camera datum badge", (2.45, -0.73, 0.076), (0.46, 0.58, 0.094), METAL)
    s.text("EYE 2.4", (2.45, -0.73, 0.128), 0.14, BONE)
    for label in s.scene.objects:
        if label.type == "FONT":
            label.visible_glossy = False
            label.visible_shadow = False
    camera = geometry.perspective((0, 0, 2.4), (3.2, 0, 0), 38)
    return camera, marks


def sun(s):
    bulb = bpy.data.lights.new("Continuous sunlight ray", "SUN")
    bulb.energy = 3.2
    bulb.angle = 0.003
    obj = bpy.data.objects.new(bulb.name, bulb)
    s.scene.collection.objects.link(obj)
    obj.rotation_euler = Vector((2, 0, -1)).to_track_quat("-Z", "Y").to_euler()


def shadows(s, w):
    s.scene.world.color = (0.06, 0.06, 0.06)
    sun(s)
    s.box(
        "Matte receiving pavement",
        (11.0, 0, -0.075),
        (14.5, 7.0, 0.15),
        (0.47, 0.52, 0.43),
    )
    s.box("Service side low threshold", (12.8, 2.17, 0.061), (8.6, 0.45, 0.12), WOOD)
    for j in range(9, 17):
        s.box(
            f"Floor register tick {j}", (j, -2.21, 0.015), (0.023, 0.17, 0.018), METAL
        )
        s.text(str(j), (j, -2.43, 0.033), 0.177, CHARCOAL)
    marks = {}
    for i, x in enumerate((9.0, 16.0)):
        key = f"x{i}"
        p = (x, -2.28, 0.071)
        s.rod(key, p, 0.069, 0.022, (BLUE, AMBER)[i], lit=True)
        marks[key] = p
    x, z = [float(v / 1000) for v in point(w)]
    s.box("Orange pendant body", (x, 0, z), (0.24, 0.34, 0.24), ORANGE)
    s.box(
        "End of a thin suspended support wire",
        (x, 0, z + 0.93),
        (0.007, 0.007, 1.85),
        METAL,
    )
    s.box("Calibration post", (9.55, -1.37, 1.0), (0.13, 0.125, 2.0), IVORY)
    s.box("Round calibration cap", (9.55, -1.37, 1.988), (0.17, 0.28, 0.024), IVORY)
    s.rod(
        "Reference post center registration",
        (9.55, -1.74, 0.051),
        0.077,
        0.017,
        TEAL,
        lit=True,
    )
    s.text("POST 2.0", (9.55, -1.98, 0.035), 0.161, CHARCOAL)
    marks["post"] = (9.55, -1.74, 0.051)
    marks["post_end"] = (13.526, -1.37, 0)
    marks["pendant_shadow"] = (w["shadow"] / 1000, 0, 0)
    for register in s.scene.objects:
        if register.type == "FONT" or register.name.startswith("Floor register tick"):
            register.visible_shadow = False
    return s.plan_camera(12.55, -0.18, 8.68, "Sun-shadow witness"), marks


def front_panel(s, w, role):
    room(s, 6)
    near = role == 3
    a, b = w["panels"][0 if near else 1]
    x = (a + b) / 2000
    windows = w["windows"][:1] if near else w["windows"][1:]
    name = "near" if near else "far"
    panel(s, name, (a, b), windows)
    marks = {}
    for k, y, z, color in (
        ("y0", -4.0, 3.51, BLUE),
        ("y1", 4.0, 3.51, AMBER),
        ("z0", 3.96, 1.86, BLUE),
        ("z1", 3.96, 3.6, AMBER),
    ):
        p = (x - 0.060, y, z)
        s.rod(k, p, 0.070, 0.018, color, wall=True, lit=True)
        marks[k] = p
        if k in ("y0", "y1"):
            paper(s, f"{y:g}", (x - 0.067, y, 3.73), size=0.13, vertical=True)
        else:
            paper(s, f"{z:g}", (x - 0.067, 4.24, z), size=0.13, vertical=True)
    for i, wnd in enumerate(windows):
        limits = [u / 1000 for u in wnd]
        y0, y1, z0, z1 = limits
        for j, (y, z, col) in enumerate(((y0, z0, TEAL), (y1, z1, RUST))):
            p = (x - 0.052, y, z)
            key = f"w{i}{j}"
            s.rod(key, p, 0.067, 0.017, col, wall=True, lit=True)
            marks[key] = p
    paper(
        s,
        name.upper() + " SCREEN",
        (x - 0.067, 0, 3.84),
        col=CHARCOAL,
        size=0.21,
        vertical=True,
    )
    return s.wall_camera(
        x - 0.15, 0, 2.49, 10.1, name.capitalize() + " panel extent"
    ), marks


def low_plan(s, w):
    room(s, 6)
    marks = {}
    for index, c in enumerate("ABCD"):
        y = w["eyes"][index] / 1000
        p = (0, y, 0.079)
        s.rod(c, p, 0.104, 0.018, KEYS[index], lit=True)
        s.text(c, (0.33, y, 0.043), 0.21)
        marks[c] = p
    for i, face in enumerate(w["panels"]):
        name = ("near", "far")[i]
        panel(s, name, face, w["windows"][:1] if i == 0 else w["windows"][1:])
        for j, x in enumerate(face):
            p = (x / 1000, -2.05 if j == 0 else 2.67, 3.706)
            key = f"{name}{j}"
            s.rod(key, p, 0.072, 0.014, (TEAL, RUST)[j], lit=True)
            marks[key] = p
        s.text(name.upper(), (sum(face) / 2000 - 0.34, 3.72, 0.023), 0.19)
    for j in range(6):
        s.box(
            f"Depth unit {j}", (j, -3.96, 0.062), (0.028, 0.14, 0.018), BONE, lit=True
        )
        s.text(str(j), (j, -4.20, 0.047), 0.16, CHARCOAL)
    for k, x, y, col in (
        ("x0", 0.0, -4.11, BLUE),
        ("x1", 5.0, -4.11, AMBER),
        ("y0", 1.44, -4.0, BLUE),
        ("y1", 1.44, 4.5, AMBER),
    ):
        p = (x, y, 0.075)
        s.rod(k, p, 0.083, 0.020, col, lit=True)
        marks[k] = p
    s.text("POND AXIS", (1.18, 0.04, 0.048), 0.185)
    cam = s.plan_camera(2.54, 0.03, 10.55, "Common station and panel plan")
    cam.rotation_euler.z = pi / 2
    return cam, marks


def fixture(s, w, role):
    if role == 1:
        return water_photo(s, w)
    if role == 2:
        return shadows(s, w)
    if role in (3, 4):
        return front_panel(s, w, role)
    if role == 5:
        return low_plan(s, w)
    room(s, 6)
    s.box("Accessory desk", (3, 2.42, 0.57), (2.0, 1.1, 1.11), WOOD)
    s.rod("Detached warm lamp", (2.85, 2.50, 1.27), 0.22, 0.26, ORANGE)
    s.box("Lamp packaging", (3.42, 2.40, 1.18), (0.59, 0.45, 0.11), METAL)
    s.text("SERVICE", (2.68, 2.17, 1.137), 0.18, BONE)
    return s.direct_panel(
        (0.94, -0.9, 4.55), (2.87, 2.44, 1.18), 4.7, "Detached service lamp"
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
