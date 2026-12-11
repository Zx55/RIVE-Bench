"""Dressed CPU photographs of the vat, its liners, tray, and removable hangers."""

from collections.abc import Callable
from math import cos, pi, radians, sin
from pathlib import Path
from random import Random
from typing import Any

import bpy
from bpy_extras.object_utils import world_to_camera_view
from bpy.types import Material, Object, Scene
from mathutils import Vector

from spatial_benchmark.blender import geometry as g
from spatial_benchmark.blender.objects import area, cube, cylinder
from spatial_benchmark.dataset.authoring.spec import (
    Capture,
    CaptureSession,
    Record,
    RenderedCapture,
    RenderRequest,
)
from spatial_benchmark.dataset.case import RenderPreset

from .geometry import LAYOUT, tide_line
from .layout import (
    ARM_RADIUS,
    BORED_RING_RADIUS,
    LINER_CORNERS,
    PALETTE_PATCH,
    POST_RADIUS,
    POST_STATIONS,
    RING_RADIUS,
    RING_THICKNESS,
    role_state,
)

Point3 = tuple[float, float, float]
Point2 = tuple[float, float]
TOOL_ZERO_Z = 0.0
METERS = {
    3: ((-0.47, -0.954, 0.075), (0.53, -0.954, 0.075)),
    5: ((0.849, -0.111, TOOL_ZERO_Z), (0.849, -0.111, 1.0)),
}
CAMERAS = {
    1: ((0.0, 0.03, 0.751), 0.0, 6.0, 1.97),
    2: ((0.0, 0.03, 0.751), 0.0, 174.0, 1.97),
    3: ((0.02, -0.040, 0.45), 0.0, -4.0, 2.77),
    4: ((0.00, 0.01, 0.76), 0.0, 84.0, 2.41),
    5: ((0.045, 0, 0.59), 90.0, 0.0, 2.18),
}
MATERIALS = {
    "stone1": ((0.27, 0.219, 0.150), 0.0, 0.79),
    "stone2": ((0.30, 0.258, 0.193), 0.0, 0.77),
    "stone3": ((0.35, 0.278, 0.204), 0.0, 0.82),
    "stone4": ((0.25, 0.24, 0.19), 0.0, 0.80),
    "grout": ((0.123, 0.127, 0.110), 0.0, 0.95),
    "wood": ((0.15, 0.122, 0.077), 0.0, 0.65),
    "cedar": ((0.29, 0.19, 0.087), 0.0, 0.57),
    "leaf": ((0.10, 0.187, 0.064), 0.0, 0.82),
    "wall": ((0.28, 0.261, 0.210), 0.0, 0.83),
    "frame": ((0.123, 0.186, 0.181), 0.18, 0.46),
    "zinc": ((0.30, 0.35, 0.37), 0.30, 0.49),
    "zinc_dark": ((0.13, 0.18, 0.184), 0.37, 0.61),
    "steel": ((0.22, 0.31, 0.32), 0.31, 0.51),
    "floor": ((0.36, 0.41, 0.37), 0.22, 0.48),
    "silver": ((0.63, 0.67, 0.57), 0.32, 0.44),
    "rubber": ((0.038, 0.048, 0.046), 0.0, 0.73),
    "red": ((0.50, 0.049, 0.019), 0.0, 0.48),
    "teal": ((0.019, 0.258, 0.269), 0.0, 0.46),
    "graphite": ((0.028, 0.036, 0.047), 0.0, 0.54),
    "brass": ((0.56, 0.321, 0.053), 0.39, 0.44),
    "ivory": ((0.86, 0.83, 0.70), 0.0, 0.6),
    "ruler": ((0.60, 0.40, 0.142), 0.0, 0.57),
    "ink": ((0.032, 0.027, 0.021), 0.0, 0.76),
    "liner_top": ((0.24, 0.33, 0.36), 0.23, 0.52),
    "liner_wet": ((0.26, 0.299, 0.23), 0.16, 0.67),
    "lime_edge": ((0.73, 0.58, 0.299), 0.0, 0.71),
}


def material(name: str, spec: tuple[Point3, float, float]) -> Material:
    color, metallic, roughness = spec
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    shader = mat.node_tree.nodes["Principled BSDF"]
    shader.inputs["Base Color"].default_value = (*color, 1)
    shader.inputs["Metallic"].default_value = metallic
    shader.inputs["Roughness"].default_value = roughness
    return mat


def fleck(mat: Material, scale: float, amount: float, bump: float) -> None:
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    pbr = nodes["Principled BSDF"]
    core = tuple(pbr.inputs["Base Color"].default_value[:3])
    texture = nodes.new("ShaderNodeTexNoise")
    texture.inputs["Scale"].default_value = scale
    texture.inputs["Detail"].default_value = 2.5
    position = nodes.new("ShaderNodeTexCoord")
    links.new(position.outputs["Object"], texture.inputs["Vector"])
    ramp = nodes.new("ShaderNodeValToRGB")
    for element, f in zip(
        ramp.color_ramp.elements, (1 - amount, 1 + amount), strict=True
    ):
        element.color = (*(min(1.0, component * f) for component in core), 1.0)
    links.new(texture.outputs["Fac"], ramp.inputs[0])
    links.new(ramp.outputs[0], pbr.inputs["Base Color"])
    if bump > 0:
        normal = nodes.new("ShaderNodeBump")
        normal.inputs["Strength"].default_value = bump
        normal.inputs["Distance"].default_value = 0.004
        links.new(texture.outputs["Fac"], normal.inputs["Height"])
        links.new(normal.outputs[0], pbr.inputs["Normal"])


def palette() -> dict[str, Material]:
    mats = {name: material(name, spec) for name, spec in MATERIALS.items()}
    for label, color in PALETTE_PATCH.items():
        mats[label] = material(label, (color, 0.03, 0.67))
    for name in ("stone1", "stone2", "stone3", "stone4", "wood", "cedar", "wall"):
        fleck(mats[name], 17.0, 0.24, 0.19)
    for name in ("liner_top", "liner_wet", "floor", "lime_edge"):
        fleck(mats[name], 83.0, 0.12 if name != "lime_edge" else 0.21, 0.05)
    return mats


def block(
    name: str,
    xyz: Point3,
    dimensions: Point3,
    mat: Material,
    bevel: float = 0.0,
    azimuth: float = 0.0,
) -> Object:
    obj = cube(name, xyz, dimensions, mat, bevel)
    obj.rotation_euler.z = radians(azimuth)
    return obj


def disk(name: str, pos: Point3, radius: float, depth: float, mat: Material) -> Object:
    obj = cylinder(name, pos, radius, depth, mat)
    for poly in obj.data.polygons:
        poly.use_smooth = len(poly.vertices) == 4
    return obj


def mesh(
    name: str,
    vertices: list[Point3],
    faces: list[tuple[int, ...]],
    mats: list[Material],
) -> Object:
    data = bpy.data.meshes.new(name)
    data.from_pydata(vertices, [], faces)
    data.update()
    item = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(item)
    for m in mats:
        data.materials.append(m)
    return item


def ring(
    name: str,
    pos: Point3,
    inner: float,
    outer: float,
    thick: float,
    mat: Material,
) -> Object:
    x, y, z = pos
    sides = 48
    vertices = [
        (
            x + radius * cos(i * 2 * pi / sides),
            y + radius * sin(i * 2 * pi / sides),
            height,
        )
        for height in (z - thick / 2, z + thick / 2)
        for radius in (outer, inner)
        for i in range(sides)
    ]
    faces = []
    for i in range(sides):
        j = (i + 1) % sides
        faces.extend(
            (
                (i, j, 2 * sides + j, 2 * sides + i),
                (sides + j, sides + i, 3 * sides + i, 3 * sides + j),
                (2 * sides + i, 2 * sides + j, 3 * sides + j, 3 * sides + i),
                (j, i, sides + i, sides + j),
            )
        )
    return mesh(name, vertices, faces, [mat])


def text(
    glyph: str,
    xyz: Point3,
    height: float,
    mat: Material,
    vertical: bool = False,
    spin: float = 0,
) -> None:
    data = bpy.data.curves.new(glyph, "FONT")
    data.body, data.size = glyph, height
    data.align_x, data.align_y = "CENTER", "CENTER"
    obj = bpy.data.objects.new(glyph, data)
    obj.location = xyz
    obj.rotation_euler = (pi / 2 if vertical else 0.0, 0.0, radians(spin))
    bpy.context.collection.objects.link(obj)
    data.materials.append(mat)


def screw(
    name: str,
    xyz: Point3,
    material_name: str,
    mats: dict[str, Material],
    r: float,
) -> Point3:
    x, y, z = xyz
    disk(name + " washer", (x, y, z + 0.0008), r * 1.29, 0.0015, mats["zinc_dark"])
    disk(name + " indexed cap", (x, y, z + 0.0025), r, 0.0034, mats[material_name])
    return (x, y, z + 0.0042)


def patio(m: dict[str, Material], clutter: bool, role: int) -> None:
    paving_z = -0.235
    block("Paved yard base", (0, 0, paving_z - 0.043), (6.4, 6.2, 0.075), m["grout"])
    rng = Random(869)
    for row in range(-5, 6):
        for col in range(-5, 6):
            key = f"stone{rng.randrange(1, 5)}"
            block(
                "Setts in the paved wash yard",
                (0.52 * col + (0.26 if row % 2 else 0), 0.39 * row, paving_z),
                (0.507, 0.376, 0.027),
                m[key],
                0.009,
            )
    if role == 5:
        block(
            "Wash-yard low stone wall",
            (0, 0.62, 0.46),
            (5.20, 0.21, 1.54),
            m["wall"],
            0.015,
        )
        block("Capping tile", (0, 0.62, 1.245), (5.20, 0.30, 0.059), m["stone3"], 0.011)
        for index in range(4):
            x = -1.30 + 0.81 * index
            disk(
                "Terracotta plant pot behind the yard wall",
                (x, 0.94, 1.23),
                0.13,
                0.22,
                m["cedar"],
            )
            for leaf in range(12):
                phase = leaf * 2 * pi / 12
                loc = (
                    x + 0.11 * cos(phase),
                    0.94 + 0.10 * sin(phase),
                    1.30 + 0.19 * rng.uniform(0.4, 0.85),
                )
                bpy.ops.mesh.primitive_uv_sphere_add(
                    segments=12, ring_count=6, radius=1.0, location=loc
                )
                tip = bpy.context.object
                tip.name = "Leaves on the far edge of the paving yard"
                tip.scale = (0.028, 0.044, 0.078)
                tip.rotation_euler = (0.46 * sin(phase), 0.43 * cos(phase), phase)
                tip.data.materials.append(m["leaf"])
    if not clutter:
        return
    if role in (1, 2, 4):
        block(
            "Fixed terracotta planter brim",
            (-1.08, 0.47, 0.72),
            (0.24, 0.54, 0.066),
            m["cedar"],
            0.016,
        )
        block(
            "Settling brush set on side bench",
            (0.961, -0.923, 0.755),
            (0.30, 0.061, 0.035),
            m["wood"],
            0.012,
            22,
        )
        block(
            "Short pale cleaning bristles",
            (0.855, -0.960, 0.741),
            (0.105, 0.069, 0.046),
            m["ruler"],
            0.007,
            22,
        )
    elif role == 3:
        block(
            "Clear apron timber off to side",
            (-1.1, 0.23, -0.174),
            (0.15, 0.68, 0.081),
            m["wood"],
            0.011,
            3,
        )
    else:
        block(
            "Spare cedar beam off the instrument stand",
            (0.88, -0.34, -0.143),
            (0.33, 0.16, 0.025),
            m["cedar"],
            0.006,
            16,
        )


def panel_table(m: dict[str, Material]) -> None:
    block(
        "Padded timber service trestle",
        (0, 0.02, 0.667),
        (1.86, 1.39, 0.116),
        m["wood"],
        0.013,
    )
    for x in (-0.72, 0.72):
        for y in (-0.49, 0.49):
            block(
                "Fixed service trestle leg",
                (x, y, 0.22),
                (0.107, 0.12, 0.91),
                m["wood"],
                0.008,
            )


def liner_point(u: float, v: float, thickness: float = 0.742) -> Point3:
    return (-u, v - LAYOUT["wall_height"] / 2, thickness)


def liner(role: int, node: Record, m: dict[str, Material]) -> Record:
    pane = "front" if role == 1 else "side"
    panel_table(m)
    surface_z = 0.742
    view_width = node["inner_half_width"]
    h = node["wall_height"]
    intercept, slope = tide_line(node, pane)
    rand = Random(711 if role == 1 else 328)
    xs = [-view_width + 2 * view_width * i / 48 for i in range(49)]
    centers = [intercept + slope * u + rand.uniform(-0.0011, 0.0011) for u in xs]
    # Patina, pale residue and clean metal meet on one opaque mesh surface.
    # No coplanar decals or view-dependent geometry is used for the mark.
    vertices = [
        liner_point(u, v, surface_z)
        for u, center in zip(xs, centers, strict=True)
        for v in (0.0, center - 0.012, center, h)
    ]
    faces = []
    for i in range(len(xs) - 1):
        for strip in range(3):
            k = 4 * i + strip
            faces.append((k + 1, k + 5, k + 4, k))
    card = mesh(
        "One continuous galvanized liner with mineral-band material regions",
        vertices,
        faces,
        [m["liner_wet"], m["lime_edge"], m["liner_top"]],
    )
    for polygon in card.data.polygons:
        polygon.material_index = polygon.index % 3
    solid = card.modifiers.new("Actual galvanized sheet thickness", "SOLIDIFY")
    solid.thickness = 0.008
    for u in (-0.796, 0.796):
        block(
            "Folded liner side edge",
            liner_point(u, h / 2, surface_z + 0.007),
            (0.017, h, 0.013),
            m["steel"],
            0.003,
        )
    for depth in (0.002, h - 0.008):
        block(
            "Liner flanged horizontal lip",
            liner_point(0, depth, surface_z + 0.007),
            (1.626, 0.027, 0.016),
            m["silver"],
            0.003,
        )
    for u in (-0.755, 0.755):
        block(
            "Bottom liner locating tab",
            liner_point(u, -0.022, surface_z + 0.003),
            (0.064, 0.083, 0.013),
            m["zinc_dark"],
            0.004,
        )
        screw(
            "Lower mounting stud",
            liner_point(u, -0.029, surface_z + 0.010),
            "silver",
            m,
            0.012,
        )
    registration = {}
    for color, positions in node["liner_mount_keys"][pane].items():
        for index, u in enumerate(positions):
            registration[f"{color}_{index}"] = screw(
                "Liner mounting key", liner_point(u, h - 0.044), color, m, 0.022
            )
    marks = {
        name: screw(
            "Flat liner survey rim fastener", liner_point(u, v), "silver", m, 0.014
        )
        for name, (u, v) in LINER_CORNERS.items()
    }
    stripe_marks = [
        (u, liner_point(u, intercept + slope * u - 0.006, surface_z))
        for u in (-0.64, -0.34, 0.0, 0.34, 0.64)
    ]
    return {
        "plane_sections": [intercept, slope],
        "stage_face": pane,
        "survey_xyz": marks,
        "keys_xyz": registration,
        "trace_xyz": [point for _, point in stripe_marks],
        "mesh_surface_breaks": [list(p) for p in zip(xs, centers, strict=True)],
    }


def tray_keys(z: float, m: dict[str, Material]) -> dict[str, Point3]:
    locators = {}
    for tone, positions in LAYOUT["tray_keys"].items():
        for i, (x, y) in enumerate(positions):
            locators[f"{tone}_{i}"] = screw(
                "Tray keyed sit locator", (x, y, z), tone, m, 0.021
            )
    return locators


def ruler(role: int, m: dict[str, Material]) -> list[Point3]:
    p, q = METERS[role]
    x, y, z = p
    vertical = role == 5
    if vertical:
        block(
            "Oak folding metre rule held vertical",
            (x, y + 0.011, z + 0.490),
            (0.072, 0.021, 1.052),
            m["ruler"],
            0.002,
        )
    else:
        block(
            "Oak folding metre rule across the vat alignment rail",
            (x + 0.503, y, z - 0.009),
            (1.014, 0.061, 0.017),
            m["ruler"],
            0.002,
        )
    dot_positions = []
    for i in range(21):
        value = i / 20
        length = 0.024 if i % 5 == 0 else 0.011
        if vertical:
            block(
                "Ruler graduation",
                (x + 0.031 - length / 2, y - 0.0002, z + value),
                (length, 0.0004, 0.0024),
                m["ink"],
            )
        else:
            block(
                "Ruler graduation",
                (x + value, y - 0.027 + length / 2, z + 0.0002),
                (0.0024, length, 0.0004),
                m["ink"],
            )
        if i not in (0, 20):
            continue
        pos = (
            (x - 0.012, y - 0.0009, z + value)
            if vertical
            else (x + value, y + 0.010, z + 0.0007)
        )
        if vertical:
            pin = disk(
                "Round stop marked in the measure face",
                pos,
                0.0075,
                0.001,
                m["graphite"],
            )
            pin.rotation_euler.x = pi / 2
        else:
            disk(
                "Round stop marked in the measure face",
                pos,
                0.0075,
                0.001,
                m["graphite"],
            )
        dot_positions.append(pos)
    ticks = (
        ((0.027, "0"), (0.50, "50"), (0.968, "100"))
        if vertical
        else ((0.052, "0"), (0.50, "50"), (0.95, "100"))
    )
    for value, title in ticks:
        xyz = (
            (x - 0.009, y - 0.0007, z + value)
            if vertical
            else (x + value, y + 0.010, z + 0.0007)
        )
        text(title, xyz, 0.026, m["ink"], vertical=vertical)
    return dot_positions


def hanger(
    label: str,
    center: Point3,
    frame_z: float,
    node: Record,
    m: dict[str, Material],
    side: bool,
) -> Record:
    x, y, z = center
    sx = x + node["hanger_stem_offset_x"]
    base = disk(
        "Magnetic base with rubberized edge",
        (sx, y, frame_z + 0.015),
        node["hanger_base_radius"],
        0.030,
        m["rubber"],
    )
    disk(
        "Nickel-plated bore on top of magnetic base",
        (sx, y, frame_z + 0.031),
        0.029,
        0.013,
        m["silver"],
    )
    post = disk(
        "Actual telescoping hollow post",
        (sx, y, (frame_z + 0.031 + z) / 2),
        POST_RADIUS,
        z - frame_z - 0.031,
        m["steel"],
    )
    if side:
        disk("Post clamp collar", (sx, y, frame_z + 0.112), 0.022, 0.032, m["zinc"])
    span = x - sx - 0.031
    arm = disk(
        "Horizontal arm welded to post",
        (sx + span / 2, y, z),
        ARM_RADIUS,
        span + 0.012,
        m["steel"],
    )
    arm.rotation_euler.y = pi / 2
    bore = ring(
        "Brass hanger eye with open bore",
        center,
        BORED_RING_RADIUS,
        RING_RADIUS,
        RING_THICKNESS,
        m["brass"],
    )
    plate_x = x - 0.088
    block(
        "Letter plate on hanger",
        (plate_x, y, z + 0.014),
        (0.074, 0.060, 0.019),
        m[label],
        0.003,
    )
    text(label, (plate_x, y, z + 0.0244), 0.043, m["ivory"])
    if side:
        block(
            "Vertical repeat hanger label plate",
            (plate_x, y - 0.030, z),
            (0.073, 0.007, 0.050),
            m[label],
            0.002,
        )
        text(label, (plate_x, y - 0.034, z + 0.001), 0.037, m["ivory"], vertical=True)
    return {
        "eye_xyz": [x, y, z],
        "stem_xyz": [sx, y, frame_z],
        "base_radius": node["hanger_base_radius"],
        "stem_radius": POST_RADIUS,
        "arm_radius": ARM_RADIUS,
        "bore_radius": BORED_RING_RADIUS,
        "bore_thickness": RING_THICKNESS,
        "object_names": [base.name, post.name, arm.name, bore.name],
    }


def vat(node: Record, m: dict[str, Material]) -> Record:
    h = node["wall_height"]
    block(
        "Square galvanized tank bottom",
        (0, 0, -0.035),
        (1.74, 1.74, 0.070),
        m["floor"],
        0.012,
    )
    for signed in (+1, -1):
        p = signed * 0.831
        block(
            "Finite east or west vessel side",
            (p, 0, h / 2),
            (0.063, 1.73, h),
            m["frame"],
            0.008,
        )
        block(
            "Finite front or rear vessel side",
            (0, p, h / 2),
            (1.73, 0.063, h),
            m["frame"],
            0.008,
        )
        block(
            "Rolled long rim", (p, 0, h + 0.018), (0.119, 1.81, 0.046), m["zinc"], 0.009
        )
        block(
            "Rolled short rim",
            (0, p, h + 0.019),
            (1.81, 0.119, 0.047),
            m["zinc"],
            0.009,
        )
    for x in (-0.69, 0.69):
        for y in (-0.69, 0.69):
            block(
                "Bolted exterior trough cradle foot",
                (x, y, -0.15),
                (0.19, 0.21, 0.129),
                m["frame"],
                0.012,
            )
    for material_name, xvals in node["liner_mount_keys"]["front"].items():
        for x in xvals:
            screw(
                "Front liner rim key", (x, -0.859, h + 0.042), material_name, m, 0.022
            )
    for material_name, yvals in node["liner_mount_keys"]["side"].items():
        for y in yvals:
            screw("Side liner rim key", (0.859, y, h + 0.042), material_name, m, 0.022)
    keys = tray_keys(0.0003, m)
    posts = {
        letter: hanger(letter, tuple(point), 0.0, node, m, side=False)
        for letter, point in node["hanger_eye_centers"].items()
    }
    # Independent pairs of corner pins fix tray alignment and its physical scale.
    gauges = {
        name: screw(
            "Vat floor survey pin",
            (x, y, 0.0003),
            "silver",
            m,
            0.014,
        )
        for name, (x, y) in {
            "nw": (-0.752, 0.752),
            "ne": (0.752, 0.752),
            "se": (0.752, -0.752),
            "sw": (-0.752, -0.752),
        }.items()
    }
    # The metre stick rests on the adjoining low apron, as a common scale reference.
    block(
        "External meter rule ledge",
        (0.042, -0.952, 0.034),
        (1.11, 0.086, 0.060),
        m["wood"],
        0.009,
    )
    return {
        "keys_xyz": keys,
        "survey_xyz": gauges,
        "ruler_xyz": ruler(3, m),
        "hangers": posts,
    }


def floor_tray(node: Record, m: dict[str, Material]) -> Record:
    panel_table(m)
    height = 0.749
    block(
        "Removable flanged floor liner",
        (0, 0, height - 0.014),
        (1.597, 1.597, 0.028),
        m["floor"],
        0.007,
    )
    for s in (-1, 1):
        block(
            "Rolled tray fore edge",
            (0, s * 0.794, height + 0.009),
            (1.595, 0.020, 0.018),
            m["zinc"],
            0.003,
        )
        block(
            "Rolled tray side edge",
            (s * 0.794, 0, height + 0.008),
            (0.020, 1.595, 0.016),
            m["zinc"],
            0.003,
        )
    labels = {}
    for letter, (x0, y0, x1, y1) in node["floor_patches"].items():
        x, y = (x0 + x1) / 2, (y0 + y1) / 2
        block(
            "Flush colored floor patch " + letter,
            (x, y, height + 0.0005),
            (x1 - x0, y1 - y0, 0.001),
            m[letter],
        )
        text(letter, (x, y, height + 0.0012), 0.060, m["ivory"])
        labels[letter] = [(x0, y0, height + 0.001), (x1, y1, height + 0.001)]
    keys = tray_keys(height + 0.0003, m)
    gauges = {
        name: screw(
            "Tray corner survey pin",
            (x, y, height + 0.0003),
            "silver",
            m,
            0.014,
        )
        for name, (x, y) in {
            "nw": (-0.752, 0.752),
            "ne": (0.752, 0.752),
            "se": (0.752, -0.752),
            "sw": (-0.752, -0.752),
        }.items()
    }
    return {"keys_xyz": keys, "survey_xyz": gauges, "patch_xyz": labels}


def post_survey(node: Record, m: dict[str, Material]) -> Record:
    block(
        "Straight survey stand supporting liberated hanger feet",
        (0, 0.026, -0.040),
        (1.91, 0.218, 0.08),
        m["wood"],
        0.008,
    )
    stripe_y = -0.084
    block(
        "Pale stand-top zero line repeated across the front of the fixture",
        (0, stripe_y, -0.002),
        (1.905, 0.003, 0.004),
        m["ivory"],
    )
    block(
        "Steel rule bracket fixed to datum stand",
        (0.849, -0.091, -0.022),
        (0.088, 0.049, 0.024),
        m["zinc_dark"],
    )
    for x in (-0.716, 0.733):
        block(
            "Survey stand low timber support",
            (x, 0.018, -0.144),
            (0.13, 0.22, 0.132),
            m["wood"],
            0.008,
        )
    posts = {
        mark: hanger(
            mark,
            (station + 0.16, 0.03, node["hanger_eye_centers"][mark][2]),
            0.0,
            node,
            m,
            side=True,
        )
        for mark, station in POST_STATIONS.items()
    }
    return {
        "hangers": posts,
        "ruler_xyz": ruler(5, m),
        "stand_zero_xyz": [(-0.935, stripe_y, 0.0), (0.935, stripe_y, 0.0)],
    }


def make_camera(role: int, name: str) -> Object:
    aim, tilt, spin, scale = CAMERAS[role]
    camera = g.perspective((0, -4, 5), aim, 50)
    camera.rotation_euler = (radians(tilt), 0, radians(spin))
    camera.location = Vector(aim) + camera.rotation_euler.to_matrix() @ Vector(
        (0, 0, 5)
    )
    camera.data.type = "ORTHO"
    camera.data.ortho_scale = scale
    camera.data.sensor_fit = "HORIZONTAL"
    camera.name = name
    return camera


def lamps(scene: Scene, role: int) -> None:
    if role == 3:
        # The workshop's axial inspection light sends shadows directly behind
        # each component in this overhead shot, including the telescoping post.
        scene.world.color = (0, 0, 0)
        scene.cycles.diffuse_bounces = 0
        scene.cycles.glossy_bounces = 0
        data = bpy.data.lights.new("Axial inspection flood", "SUN")
        data.energy = 2.4
        data.angle = 0.0
        lamp = bpy.data.objects.new(data.name, data)
        bpy.context.collection.objects.link(lamp)
        return
    scene.world.use_nodes = True
    sky = scene.world.node_tree.nodes["Background"]
    sky.inputs["Color"].default_value = (0.76, 0.82, 0.92, 1.0)
    sky.inputs["Strength"].default_value = 0.52
    for loc, size, energy, aim in (
        ((-2.7, -2.9, 4.9), 4.5, 320, (0, 0, 0.5)),
        ((2.4, 1.35, 3.65), 3.6, 185, (0, 0, 0.45)),
    ):
        lamp = area(loc, size, energy)
        lamp.rotation_euler = (
            (Vector(aim) - lamp.location).to_track_quat("-Z", "Y").to_euler()
        )


def projection(scene: Scene, camera: Object, xyz: Point3) -> list[float]:
    seen = world_to_camera_view(scene, camera, Vector(xyz))
    return [
        round(scene.render.resolution_x * seen.x, 5),
        round(scene.render.resolution_y * (1 - seen.y), 5),
    ]


def map_points(data: Any, project: Callable[[Point3], list[float]]) -> Any:
    if isinstance(data, dict):
        return {k: map_points(v, project) for k, v in data.items()}
    if len(data) == 3 and all(isinstance(c, int | float) for c in data):
        return project(tuple(data))
    return [map_points(v, project) for v in data]


def session(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    info = {}

    def prepare(capture: Capture) -> Scene:
        role, variant = role_state(capture.variant, capture.view.id)
        node = layout["worlds"][variant]
        scene = g.scene()
        g.configure_render(
            scene, preset.width, preset.height, preset.threads, preset.samples
        )
        scene.view_settings.view_transform = "AgX"
        scene.cycles.max_bounces = 3
        scene.cycles.glossy_bounces = 1
        scene.cycles.diffuse_bounces = 1
        scene.render.image_settings.color_mode = "RGB"
        for field in scene.render.bl_rna.properties:
            if field.identifier.startswith("use_stamp_"):
                setattr(scene.render, field.identifier, False)
        mats = palette()
        patio(mats, request.extra_clutter or preset.background_clutter, role)
        lamps(scene, role)
        if role in (1, 2):
            found = liner(role, node, mats)
        elif role == 3:
            found = vat(node, mats)
        elif role == 4:
            found = floor_tray(node, mats)
        else:
            found = post_survey(node, mats)
        make_camera(role, capture.view.name)
        info[capture.variant, capture.view.id] = found | {
            "role": role,
            "world": variant,
            "camera_ortho": True,
            "engine": scene.render.engine,
            "device": scene.cycles.device,
            "frame_scale_m": CAMERAS[role][3],
            "receiver_axial_illumination": role == 3,
        }
        return scene

    def inspect(scene: Scene, cam: Object, capture: Capture) -> Record:
        row = info[capture.variant, capture.view.id]
        observed = {key: value for key, value in row.items() if key.endswith("_xyz")}
        if "hangers" in row:
            observed["eye_xyz"] = {
                key: value["eye_xyz"] for key, value in row["hangers"].items()
            }
        return row | {
            "size_px": [scene.render.resolution_x, scene.render.resolution_y],
            "witness_pixels": map_points(
                observed, lambda xyz: projection(scene, cam, xyz)
            ),
        }

    def finish(_root: Path, images: list[RenderedCapture]) -> Record:
        return {
            "stage": request.stage,
            "authored_layout": layout,
            "captures": [
                {
                    "variant": img.capture.variant,
                    "view": img.capture.view.id,
                    "sha256": img.sha256,
                    "path": img.capture.relative_path.as_posix(),
                    "findings": img.findings,
                }
                for img in images
            ],
        }

    return CaptureSession(prepare, inspect, finish_pool=finish)
