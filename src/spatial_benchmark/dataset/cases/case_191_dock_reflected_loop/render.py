"""Render a real planar water mirror and the matching grounded dock surveys."""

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
    begin,
)
from spatial_benchmark.dataset.authoring.spec import (
    CaptureSession,
    Record,
    RenderRequest,
)
from spatial_benchmark.dataset.case import RenderPreset

from .layout import answer, loop_height

ORANGE = (0.84, 0.20, 0.035)
OAK = (0.39, 0.23, 0.12)
DOCK = (0.29, 0.32, 0.30)
WALL = (0.58, 0.48, 0.33)
METAL = (0.17, 0.23, 0.27)
RAILS = (TEAL, RUST, PURPLE, AMBER)


def dock(s, x0=-1.0, x1=10.0):
    # Two timber walking platforms flank the real, unclipped water tray.
    s.bench(-1, 10, -5, 5)
    for j, yy in enumerate((-1.85, 1.85)):
        s.box(
            f"Stone dock slab {j}",
            ((x0 + x1) / 2, yy, 0.04),
            (x1 - x0, 0.55, 0.15),
            DOCK,
        )
        for x in range(0, 10):
            s.box(f"Larch slat {j} {x}", (x, yy, 0.134), (0.94, 0.42, 0.03), OAK)
    s.box("Balustrade on far bank", (5, 3.81, 1.07), (10.08, 0.15, 0.08), OAK)
    for x in (0, 2, 4, 6, 8, 10):
        s.box(f"Jetty post {x}", (x, 3.82, 0.56), (0.15, 0.14, 1.16), OAK)
    s.box("Boathouse plaster back wall", (10.0, 0.0, 2.31), (0.13, 7.6, 4.58), WALL)
    if s.dressed:
        for i, (x, y) in enumerate(
            ((1.1, -2.82), (6.2, 3.60), (3.0, 4.37), (8.3, -3.18))
        ):
            s.box(f"Dock supply crate {i}", (x, y, 0.24), (0.61, 0.48, 0.41), OAK)


def plane_water(s):
    mat = bpy.data.materials.new("Calm, finite reflective water surface")
    mat.use_nodes = True
    tree = mat.node_tree
    tree.nodes.clear()
    mirror = tree.nodes.new("ShaderNodeBsdfGlossy")
    mirror.inputs["Color"].default_value = (0.63, 0.81, 0.92, 1)
    mirror.inputs["Roughness"].default_value = 0
    fill = tree.nodes.new("ShaderNodeBsdfDiffuse")
    fill.inputs["Color"].default_value = (0.053, 0.191, 0.242, 1)
    mix = tree.nodes.new("ShaderNodeMixShader")
    mix.inputs[0].default_value = 0.10
    out = tree.nodes.new("ShaderNodeOutputMaterial")
    tree.links.new(mirror.outputs[0], mix.inputs[1])
    tree.links.new(fill.outputs[0], mix.inputs[2])
    tree.links.new(mix.outputs[0], out.inputs[0])
    geometry.block("Pond water", (3.63, 0, -0.019), (6.52, 2.90, 0.038), mat)


def torus(s, name, point, radius, thickness, color, *, horizontal=False):
    bpy.ops.mesh.primitive_torus_add(
        major_segments=48,
        minor_segments=16,
        location=point,
        major_radius=radius,
        minor_radius=thickness,
        rotation=(0, 0, 0) if horizontal else (0, pi / 2, 0),
    )
    obj = bpy.context.object
    obj.name = name
    obj.data.materials.append(s.surface(color, True))
    for p in obj.data.polygons:
        p.use_smooth = True


def water_view(s, w):
    dock(s)
    plane_water(s)
    s.scene.cycles.max_bounces = 5
    s.scene.cycles.glossy_bounces = 4
    p = w["stem_x"] / 1000
    h = float(loop_height(w) / 1000)
    s.box("Orange mooring stem", (p, 0, (h - 0.27) / 2), (0.13, 0.16, h - 0.27), ORANGE)
    torus(s, "Orange mooring loop", (p, 0, h), 0.27, 0.053, ORANGE)
    mark = {}
    for y in (-0.31, 0.31):
        for x, name, col in (
            (2.65, "near", BLUE),
            (3.20, "datum", TEAL),
            (3.75, "far", AMBER),
        ):
            pt = (x, y, 0.014)
            s.rod(f"{name} buoy {y:g}", pt, 0.056, 0.018, col, lit=True)
            if y > 0:
                mark[name] = pt
            s.text(
                f"{x:g}",
                (x, y + (0.15 if y > 0 else -0.17), 0.024),
                0.11,
                CHARCOAL if name == "far" else BONE,
            )
    for label in s.scene.objects:
        if label.type == "FONT":
            label.visible_glossy = False
            label.visible_shadow = False
    camera = geometry.perspective((0, 0, 2.4), (3.2, 0, 0), 40)
    mark["reflection"] = (p, 0, -h)
    return camera, mark


def front_letters(s, body, x, y, z, color=BONE, size=0.22, axis="y"):
    s.text(body, (x, y, z), size, color)
    s.scene.objects[f"Painted {body}"].rotation_euler = (
        pi / 2,
        0,
        0 if axis == "y" else -pi / 2,
    )


def low_survey(s, w):
    dock(s)
    mark = {}
    s.box(
        "Mooring foot in matching orange",
        (w["stem_x"] / 1000, 0, 0.35),
        (0.24, 0.27, 0.68),
        ORANGE,
    )
    s.box("Surveyed eye standard", (0, 0, 1.2), (0.13, 0.18, 2.4), METAL)
    s.box("Axial height reference", (0, 0, 0.0), (0.72, 0.30, 0.09), METAL)
    for i in range(10):
        s.box(
            f"Long axis tick {i}",
            (i, -0.16, 0.094),
            (0.027, 0.19, 0.04),
            BONE,
            lit=True,
        )
        front_letters(s, str(i), i, -0.18, 0.12, size=0.16)
    for name, x, z, col in (
        ("x0", 0.0, 0.27, BLUE),
        ("x1", 9.0, 0.27, AMBER),
        ("stem", w["stem_x"] / 1000, 0.61, RUST),
        ("h0", 0.45, 0.2, BLUE),
        ("h1", 0.45, 2.75, AMBER),
        ("eye", 0.0, 2.4, TEAL),
    ):
        p = (x, -2.25 if name in {"h0", "h1"} else -0.37, z)
        s.rod(name, p, 0.083, 0.022, col, wall=True, lit=True).rotation_euler = (
            pi / 2,
            0,
            0,
        )
        mark[name] = p
    s.box(
        "Fixed side benchmark ruler", (0.46, -0.26, 1.375), (0.082, 0.058, 2.75), DOCK
    )
    front_letters(s, "Eye", -0.29, -0.42, 2.68, size=0.21)
    front_letters(s, "2.75", 0.74, -2.28, 2.75, size=0.16)
    front_letters(s, "0.20", 0.74, -2.29, 0.20, size=0.15)
    front_letters(s, "STEM", w["stem_x"] / 1000, -0.45, 0.37, size=0.15)
    return s.direct_panel(
        (4.40, -5.4, 1.6), (4.40, 0, 1.6), 11.8, "Shore registration"
    ), mark


def rail_view(s, w):
    dock(s)
    marks = {}
    for i, (c, h, col) in enumerate(zip("ABCD", w["rail_tops"], RAILS, strict=True)):
        y = -2.4 + i * 1.49
        z = h / 1000
        s.box(f"Dock timber rail {c}", (4.0, y, z - 0.072), (0.18, 0.96, 0.144), OAK)
        for off in (-0.40, 0.40):
            s.box(
                f"Support {c} {off}", (4.0, y + off, z * 0.5), (0.18, 0.078, z), METAL
            )
        p = (3.89, y, z)
        s.rod(c, p, 0.097, 0.02, col, wall=True, lit=True)
        marks[c] = p
        front_letters(s, c, 3.84, y, z - 0.39, color=CHARCOAL, size=0.29, axis="x")
    for name, z, col in (("h0", 0.0, BLUE), ("h1", 5.3, AMBER)):
        p = (3.88, 3.56, z)
        s.rod(name, p, 0.095, 0.021, col, wall=True, lit=True)
        marks[name] = p
    s.box("Gauge stanchion", (4, 3.56, 2.65), (0.14, 0.10, 5.30), DOCK)
    for j in range(6):
        s.box(f"Gauge tick {j}", (3.89, 3.56, j), (0.03, 0.20, 0.024), BONE, lit=True)
        front_letters(s, str(j), 3.84, 3.79, j + 0.025, size=0.19, axis="x")
    return s.wall_camera(3.40, 0.43, 2.59, 9.7, "Rail tops"), marks


def roles(s, w, role):
    if role == 1:
        return water_view(s, w)
    if role == 2:
        return low_survey(s, w)
    if role == 3:
        return rail_view(s, w)
    dock(s)
    s.box("Shelf for cord reels", (1, -1.65, 0.74), (2.0, 0.80, 0.16), OAK)
    for i in range(5):
        torus(
            s,
            f"Loose dock line coil {i}",
            (1.18, -1.45, 0.88 + 0.017 * i),
            0.29 - 0.018 * i,
            0.031,
            (0.45, 0.22, 0.12),
            horizontal=True,
        )
    s.text("OLD LINE", (1.15, -1.87, 0.83), 0.16, BONE)
    return s.direct_panel(
        (0.6, -4.4, 4.03), (1.2, -1.44, 0.9), 3.34, "Unused line reel"
    ), {}


def session(
    plan: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    return begin(
        plan, request, preset, roles, {v: answer(w) for v, w in plan["worlds"].items()}
    )
