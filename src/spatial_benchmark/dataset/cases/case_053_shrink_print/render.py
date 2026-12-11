"""Finite film, gauge channels and flush tray inlays photographed in CPU Cycles."""

from math import atan2, radians
from pathlib import Path

import bpy
from bpy_extras.object_utils import world_to_camera_view
from bpy.types import Material, Object, Scene
from mathutils import Vector

from spatial_benchmark.blender import geometry as g
from spatial_benchmark.blender.objects import cube, cylinder
from spatial_benchmark.dataset.authoring.spec import (
    Capture,
    CaptureSession,
    Record,
    RenderedCapture,
    RenderRequest,
)
from spatial_benchmark.dataset.case import RenderPreset

from .geometry import perp, plate_polygon, unit
from .layout import role_state

Point3 = tuple[float, float, float]
Point2 = tuple[float, float]
PLANES = (0.039, 0.039, 0.039, 0.045, 0.045)
FRAME = (
    (0.886, (-0.003, 0.001), -8),
    (0.886, (0.001, 0.004), 7),
    (1.585, (0, 0), -6),
    (1.44, (0, -0.121), 3),
    (1.44, (0, 0.132), -3),
)
COLORS = {
    "wood": (0.28, 0.197, 0.127),
    "wood_dark": (0.218, 0.145, 0.093),
    "support": (0.125, 0.168, 0.15),
    "body": (0.237, 0.297, 0.272),
    "tray": (0.33, 0.391, 0.304),
    "panel": (0.71, 0.688, 0.542),
    "lip": (0.324, 0.376, 0.350),
    "groove": (0.052, 0.069, 0.056),
    "aluminum": (0.495, 0.532, 0.507),
    "rule": (0.677, 0.563, 0.361),
    "pale": (0.705, 0.737, 0.590),
    "preform": (0.65, 0.71, 0.548),
    "ink": (0.029, 0.044, 0.034),
    "teal": (0.027, 0.170, 0.420),
    "red": (0.490, 0.065, 0.032),
    "pin": (0.051, 0.267, 0.131),
    "A": (0.43, 0.282, 0.058),
    "B": (0.091, 0.255, 0.342),
    "C": (0.361, 0.141, 0.113),
    "D": (0.193, 0.303, 0.147),
}


def materials() -> dict[str, Material]:
    result = {}
    for name, color in COLORS.items():
        mat = bpy.data.materials.new(name)
        mat.use_nodes = True
        tree = mat.node_tree
        shader = tree.nodes["Principled BSDF"]
        shader.inputs["Base Color"].default_value = (*color, 1)
        shader.inputs["Roughness"].default_value = 0.66
        if name in {"wood", "wood_dark", "tray", "panel"}:
            coord = tree.nodes.new("ShaderNodeTexCoord")
            stretch = tree.nodes.new("ShaderNodeVectorMath")
            stretch.operation = "MULTIPLY"
            stretch.inputs[1].default_value = (
                (3.8, 0.44, 1.2) if name.startswith("wood") else (1, 1, 1)
            )
            texture = tree.nodes.new("ShaderNodeTexNoise")
            texture.inputs["Scale"].default_value = (
                26 if name.startswith("wood") else 63
            )
            ramp = tree.nodes.new("ShaderNodeValToRGB")
            ramp.color_ramp.elements[0].color = (*(x * 0.83 for x in color), 1)
            ramp.color_ramp.elements[1].color = (*(x * 1.07 for x in color), 1)
            tree.links.new(coord.outputs["Object"], stretch.inputs[0])
            tree.links.new(stretch.outputs["Vector"], texture.inputs["Vector"])
            tree.links.new(texture.outputs["Fac"], ramp.inputs[0])
            tree.links.new(ramp.outputs[0], shader.inputs["Base Color"])
        result[name] = mat
    return result


def polygon(name: str, xy: list[Point2], z: float, mat: Material) -> Object:
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata([(*p, z) for p in xy], [], [tuple(range(len(xy)))])
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(mat)
    return obj


def strip(
    name: str, a: Point2, b: Point2, width: float, z: float, mat: Material
) -> Object:
    n = perp(unit((b[0] - a[0], b[1] - a[1])))
    points = [
        (p[0] + sg * n[0] * width / 2, p[1] + sg * n[1] * width / 2)
        for p, sg in ((a, 1), (a, -1), (b, -1), (b, 1))
    ]
    return polygon(name, points, z, mat)


def text(value: str, p: Point3, size: float, mat: Material, rot: float = 0) -> None:
    font = bpy.data.curves.new(value, "FONT")
    font.body = value
    font.size = size
    font.align_x = font.align_y = "CENTER"
    item = bpy.data.objects.new(value, font)
    item.location = p
    item.rotation_euler.z = rot
    bpy.context.collection.objects.link(item)
    item.data.materials.append(mat)


def mark(x: float, y: float, z: float, r: float, mat: Material) -> Point3:
    cylinder("Flush registration pin", (x, y, z - 0.0004), r, 0.0008, mat)
    return x, y, z


def bolt(x: float, y: float, z: float, mats: dict[str, Material]) -> None:
    mark(x, y, z, 0.0069, mats["groove"])
    mark(x, y, z + 0.0007, 0.0058, mats["aluminum"])
    strip(
        "Screwdriver slot",
        (x - 0.004, y + 0.001),
        (x + 0.004, y - 0.001),
        0.0015,
        z + 0.0009,
        mats["ink"],
    )


def ruler(
    a: Point2, b: Point2, length: int, z: float, mats: dict[str, Material]
) -> Record:
    u = unit((b[0] - a[0], b[1] - a[1]))
    v = perp(u)
    chip = cube(
        "Level millimetre register",
        ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, z - 0.0025),
        (length * 0.001 + 0.026, 0.039, 0.005),
        mats["rule"],
        0.0006,
    )
    angle = atan2(u[1], u[0])
    chip.rotation_euler.z = angle
    for i in range(0, length + 1, 10):
        x, y = a[0] + u[0] * i * 0.001, a[1] + u[1] * i * 0.001
        p = (x - v[0] * 0.018, y - v[1] * 0.018)
        extend = 0.012 if i % 50 == 0 else 0.006
        strip(
            "Etched centimetre tick",
            p,
            (p[0] + extend * v[0], p[1] + extend * v[1]),
            0.00125,
            z + 0.00013,
            mats["ink"],
        )
        if i % 100 == 0 or i == length:
            text(
                str(i),
                (x + 0.009 * v[0], y + 0.009 * v[1], z + 0.00015),
                0.013,
                mats["ink"],
                angle,
            )
    points = [
        mark(p[0] - 0.004 * v[0], p[1] - 0.004 * v[1], z + 0.00022, 0.0038, mats["ink"])
        for p in (a, b)
    ]
    return {"distance_mm": length, "endpoints_xyz": points}


def cross(z: float, mats: dict[str, Material]) -> Record:
    tips = {}
    for name, u, color in (("blue", (0.8, 0.6), "teal"), ("red", (-0.6, 0.8), "red")):
        v = perp(u)
        for offset in (-0.0046, 0.0046) if name == "red" else (0,):
            a = (-u[0] * 0.101 + offset * v[0], -u[1] * 0.101 + offset * v[1])
            b = (u[0] * 0.101 + offset * v[0], u[1] * 0.101 + offset * v[1])
            strip(
                "Ink axis " + name,
                a,
                b,
                0.0036 if name == "red" else 0.0054,
                z,
                mats[color],
            )
        tri = [
            (0.122 * u[0], 0.122 * u[1]),
            (0.101 * u[0] + 0.013 * v[0], 0.101 * u[1] + 0.013 * v[1]),
            (0.101 * u[0] - 0.013 * v[0], 0.101 * u[1] - 0.013 * v[1]),
        ]
        polygon("Solid headed arrow " + name, tri, z + 0.00005, mats[color])
        tips[name] = [[*p, z] for p in tri]
    center = mark(0, 0, z + 0.00025, 0.009, mats["pin"])
    return {"origin_xyz": center, "arrow_tips_xyz": tips}


def bench(role: int, mats: dict[str, Material], clutter: bool) -> None:
    for i in range(-4, 5):
        tile = cube(
            "Wide workshop bench board",
            (i * 0.316, 0, -0.038),
            (0.312, 4, 0.052),
            mats["wood" if i % 2 else "wood_dark"],
            0.002,
        )
        tile.rotation_euler.z = 0.006
    if clutter and role in (1, 2):
        pencil = cube(
            "Parked pencil",
            (0.448, 0.227, 0),
            (0.12, 0.011, 0.011),
            mats["rule"],
            0.002,
        )
        pencil.rotation_euler.z = radians(-38)
        cylinder(
            "Spare fastener", (-0.425, -0.260, -0.005), 0.017, 0.010, mats["aluminum"]
        )
    if clutter and role in (4, 5):
        y = -0.575 if role == 4 else 0.650
        cube(
            "Fixed end of workbench",
            (0.02, y, -0.004),
            (1.37, 0.019, 0.022),
            mats["body"],
            0.002,
        )


def gauge_ink(preform: Material) -> Material:
    mat = preform.copy()
    tree = mat.node_tree
    uv = tree.nodes.new("ShaderNodeTexCoord")
    separate = tree.nodes.new("ShaderNodeSeparateXYZ")
    tree.links.new(uv.outputs["Generated"], separate.inputs[0])
    mirror = tree.nodes.new("ShaderNodeMath")
    mirror.operation = "SUBTRACT"
    mirror.inputs[0].default_value = 1
    tree.links.new(separate.outputs["X"], mirror.inputs[1])
    folded = tree.nodes.new("ShaderNodeMath")
    folded.operation = "MINIMUM"
    tree.links.new(separate.outputs["X"], folded.inputs[0])
    tree.links.new(mirror.outputs[0], folded.inputs[1])

    dist = tree.nodes.new("ShaderNodeMath")
    dist.operation = "SUBTRACT"
    dist.inputs[1].default_value = 0.013 / 0.526
    tree.links.new(folded.outputs[0], dist.inputs[0])
    distance = tree.nodes.new("ShaderNodeMath")
    distance.operation = "ABSOLUTE"
    tree.links.new(dist.outputs[0], distance.inputs[0])
    ink = tree.nodes.new("ShaderNodeMath")
    ink.operation = "LESS_THAN"
    ink.inputs[1].default_value = 0.00115 / 0.526
    tree.links.new(distance.outputs[0], ink.inputs[0])
    tone = tree.nodes.new("ShaderNodeMixRGB")
    tone.inputs[1].default_value = (*COLORS["preform"], 1)
    tone.inputs[2].default_value = (*COLORS["ink"], 1)
    tree.links.new(ink.outputs[0], tone.inputs[0])
    tree.links.new(tone.outputs[0], tree.nodes["Principled BSDF"].inputs["Base Color"])
    return mat


def coupon(node: Record, role: int, mats: dict[str, Material]) -> Record:
    z = PLANES[role - 1]
    cube(
        "Jig lower frame",
        (-0.003, 0, 0.009),
        (0.778, 0.419, 0.038),
        mats["support"],
        0.010,
    )
    cube(
        "Aged specimen inspection cover",
        (-0.003, 0, 0.032),
        (0.757, 0.392, 0.014),
        mats["body"],
        0.005,
    )
    for x, y in ((-0.361, -0.174), (0.361, -0.174), (0.361, 0.176), (-0.361, 0.176)):
        bolt(x, y, z, mats)
    gauges, widths = [], []
    inked_film = gauge_ink(mats["preform"])
    color = "teal" if role == 1 else "red"
    for i, y in enumerate((0.085, -0.068)):
        longitudinal = node["factors"][role - 1] if i else 1
        lateral = node["factors"][2 - role] if i else 1
        length = longitudinal * node["coupon_gauge_before"] * 0.001
        widths.append(0.07 * lateral)
        first, last = -0.243, -0.243 + length
        cube(
            "Fixed opaque channel under the specimen",
            (0.009, y, z + 0.001),
            (0.618, 0.102, 0.004),
            mats["groove"],
            0.0016,
        )
        top = z + 0.006
        visible_width = 0.027
        spec = length + 0.026 * longitudinal
        middle = first + length / 2
        cube(
            "Continuous visible area of the film coupon",
            (middle, y, top - 0.001),
            (spec, visible_width, 0.002),
            inked_film,
            0,
        )
        # Split the physically continuous slab where the holder entirely
        # masks it. Hidden transverse width changes cannot move the exposed
        # tessellation or alter appearance at the inspection slit.
        occulted = (widths[-1] - visible_width) / 2
        for side in (-1, 1):
            side_y = y + side * (visible_width / 2 + occulted / 2)
            cube(
                "Transverse film covered by the fixed slit jaw",
                (middle, side_y, top - 0.001),
                (spec, occulted, 0.002),
                inked_film,
                0,
            )
        for sign in (-1, 1):
            cube(
                "Opaque slit cover",
                (0.009, y + sign * 0.032, z + 0.0087),
                (0.618, 0.041, 0.0036),
                mats["lip"],
                0.001,
            )
        marks = [(x, y, top) for x in (first, last)]
        text("Heated" if i else "Before", (-0.327, y, z + 0.0003), 0.017, mats["ink"])
        gauges.append(
            {
                "ends_xyz": marks,
                "rule": ruler(
                    (first, y - 0.048), (first + 0.5, y - 0.048), 500, z + 0.00018, mats
                ),
            }
        )
    for offset in (-0.0032, 0.0058) if role == 2 else (0,):
        strip(
            "Marked material direction",
            (-0.265, 0.145 + offset),
            (-0.19, 0.145 + offset),
            0.0038,
            z + 0.00017,
            mats[color],
        )
    text("Test strip", (-0.118, 0.145, z + 0.0002), 0.020, mats["ink"])
    text("Free shrink", (0.233, 0.145, z + 0.0002), 0.017, mats["ink"])
    return {
        "gauges": gauges,
        "slit_width_m": 0.023,
        "axis_mark_on_holder": True,
        "ticks_span_coupon_width": True,
        "coupon_widths_m": widths,
        "measured_axis": "blue" if role == 1 else "red",
    }


def print_surface(node: Record, z: float, mat: Material) -> None:
    outline = [
        (-0.681, -0.417),
        (0.665, -0.417),
        (0.665, 0.347),
        (0.579, 0.444),
        (-0.681, 0.444),
    ]
    foil = polygon("Flat unclamped printed film", outline, z, mat)
    backing = foil.modifiers.new("Film thickness", "SOLIDIFY")
    backing.thickness = 0.0007
    uv = foil.data.uv_layers.new(name="Physical film chart")
    for item in foil.data.loops:
        p = foil.data.vertices[item.vertex_index].co
        uv.data[item.index].uv = (p.x + 0.7, p.y + 0.5)
    tree = mat.node_tree
    layout = tree.nodes.new("ShaderNodeUVMap")
    layout.uv_map = uv.name
    base = None
    for label, (x, y, r) in node["dots"].items():
        dist = tree.nodes.new("ShaderNodeVectorMath")
        dist.operation = "DISTANCE"
        dist.inputs[1].default_value = (x * 0.001 + 0.7, y * 0.001 + 0.5, 0)
        tree.links.new(layout.outputs["UV"], dist.inputs[0])
        inside = tree.nodes.new("ShaderNodeMath")
        inside.operation = "LESS_THAN"
        inside.inputs[1].default_value = r * 0.001
        tree.links.new(dist.outputs["Value"], inside.inputs[0])
        stain = tree.nodes.new("ShaderNodeMixRGB")
        tree.links.new(inside.outputs[0], stain.inputs[0])
        if base is None:
            stain.inputs[1].default_value = (*COLORS["pale"], 1)
        else:
            tree.links.new(base, stain.inputs[1])
        stain.inputs[2].default_value = (*COLORS[label], 1)
        base = stain.outputs[0]
    tree.links.new(base, tree.nodes["Principled BSDF"].inputs["Base Color"])


def film(node: Record, mats: dict[str, Material]) -> Record:
    z = PLANES[2]
    cube(
        "Flat workholding bed",
        (0, 0, 0.011),
        (1.469, 0.947, 0.050),
        mats["body"],
        0.008,
    )
    cube("Light film nest", (0, 0, 0.034), (1.438, 0.908, 0.008), mats["tray"], 0.002)
    print_surface(node, z, mats["pale"])
    for x, y in ((-0.707, 0.442), (0.707, 0.442), (0.707, -0.433), (-0.707, -0.433)):
        bolt(x, y, z + 0.0009, mats)
    observed = {}
    for label, (x, y, r) in node["dots"].items():
        x, y, r = x * 0.001, y * 0.001, r * 0.001
        text(label, (x + r + 0.025, y + 0.006, z + 0.00025), 0.033, mats["ink"])
        observed[label] = {
            "center_xyz": (x, y, z),
            "ray_xyz": (x + r, y, z),
            "radius_m": r,
        }
    xrule = ruler((-0.620, -0.443), (0.580, -0.443), 1200, z + 0.0001, mats)
    yrule = ruler((-0.701, -0.390), (-0.701, 0.410), 800, z + 0.0001, mats)
    return cross(z + 0.00019, mats) | {"rulers": [xrule, yrule], "dots": observed}


def pocket(
    base: Object, node: Record, label: str, z: float, mats: dict[str, Material]
) -> Record:
    x, y = (v * 0.001 for v in node["center"])
    w, h = (v * 0.002 for v in node["half"])
    angle = atan2(node["normal"][1], node["normal"][0])
    cut = cube(
        "Milled pocket blank",
        (x, y, z - 0.002),
        (w + 0.0016, h + 0.0016, 0.018),
        mats["groove"],
        0,
    )
    cut.rotation_euler.z = angle
    bpy.context.view_layer.objects.active = base
    change = base.modifiers.new("Inset pocket " + label, "BOOLEAN")
    change.operation, change.solver, change.object = "DIFFERENCE", "EXACT", cut
    bpy.ops.object.modifier_apply(modifier=change.name)
    bpy.data.objects.remove(cut, do_unlink=True)
    plate = cube(
        "Flush labeled receiver panel " + label,
        (x, y, z - 0.003),
        (w, h, 0.006),
        mats["panel"],
        0.00026,
    )
    plate.rotation_euler.z = angle
    text(label, (x, y, z + 0.00018), 0.036, mats["ink"])
    return {
        "corners_xyz": [(a * 0.001, b * 0.001, z) for a, b in plate_polygon(node)],
        "center_xyz": (x, y, z),
        "plane_m": z,
        "pocket_gap_m": 0.0008,
    }


def tray(node: Record, role: int, mats: dict[str, Material]) -> Record:
    z = PLANES[role - 1]
    labels = "AB" if role == 4 else "CD"
    low, high = (-0.465, 0.302) if role == 4 else (-0.276, 0.556)
    center = (low + high) / 2
    cube(
        "Solid tray chassis",
        (-0.006, center, 0.014),
        (1.37, high - low, 0.044),
        mats["body"],
        0.009,
    )
    base = cube(
        "Planar tray with real milled inlay pockets",
        (-0.006, center, z - 0.007),
        (1.327, high - low - 0.035, 0.014),
        mats["tray"],
        0,
    )
    panels = {
        letter: pocket(base, node["plates"][letter], letter, z, mats)
        for letter in labels
    }
    for x, y in (
        (-0.660, low + 0.027),
        (0.646, low + 0.027),
        (0.646, high - 0.027),
        (-0.660, high - 0.027),
    ):
        bolt(x, y, z + 0.0002, mats)
    row = -0.418 if role == 4 else 0.516
    bottom, top, length = (-0.39, 0.26, 650) if role == 4 else (-0.22, 0.48, 700)
    xrule = ruler((-0.520, row), (0.530, row), 1050, z + 0.0001, mats)
    yrule = ruler((-0.644, bottom), (-0.644, top), length, z + 0.0001, mats)
    return cross(z + 0.00016, mats) | {
        "rulers": [xrule, yrule],
        "panels": panels,
        "surface_plane_m": z,
    }


def camera(role: int, name: str) -> Object:
    width, center, yaw = FRAME[role - 1]
    result = g.perspective((*center, 3), (*center, 0), 50)
    result.name = name
    result.rotation_euler = (0, 0, radians(yaw))
    result.data.type = "ORTHO"
    result.data.sensor_fit = "HORIZONTAL"
    result.data.ortho_scale = width
    return result


def lights(scene: Scene) -> None:
    scene.world.color = (0, 0, 0)
    data = bpy.data.lights.new("Parallel overhead light", "SUN")
    data.energy = 2.35
    data.angle = 0.0
    light = bpy.data.objects.new("Axial daylight through shop diffuser", data)
    bpy.context.collection.objects.link(light)
    scene.cycles.diffuse_bounces = 0
    scene.cycles.glossy_bounces = 0


def map_pixels(
    scene: Scene, cam: Object, value: Record | list | tuple
) -> Record | list:
    if isinstance(value, dict):
        return {
            k: map_pixels(scene, cam, v) if isinstance(v, (dict, list, tuple)) else v
            for k, v in value.items()
        }
    if len(value) == 3 and all(isinstance(v, int | float) for v in value):
        p = world_to_camera_view(scene, cam, Vector(value))
        return [
            round(p.x * scene.render.resolution_x, 6),
            round((1 - p.y) * scene.render.resolution_y, 6),
        ]
    return [
        map_pixels(scene, cam, v) if isinstance(v, (dict, list, tuple)) else v
        for v in value
    ]


def session(
    fixture: Record, req: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    stored = {}

    def prepare(cap: Capture) -> Scene:
        role, state = role_state(cap.variant, cap.view.id)
        node = fixture["worlds"][state]
        scene = g.scene()
        g.configure_render(
            scene, preset.width, preset.height, preset.threads, preset.samples
        )
        scene.view_settings.view_transform = "AgX"
        scene.render.image_settings.color_mode = "RGB"
        lights(scene)
        mats = materials()
        bench(role, mats, req.extra_clutter or preset.background_clutter)
        if role in (1, 2):
            data = coupon(node, role, mats)
        elif role == 3:
            data = film(node, mats)
        else:
            data = tray(node, role, mats)
        stored[cap.variant, cap.view.id] = data | {
            "role": role,
            "world": state,
            "engine": scene.render.engine,
            "device": scene.cycles.device,
            "orthographic": True,
            "plane_m": PLANES[role - 1],
        }
        camera(role, cap.view.name)
        return scene

    def inspect(scene: Scene, cam: Object, cap: Capture) -> Record:
        info = stored[cap.variant, cap.view.id]
        probes = {
            k: v
            for k, v in info.items()
            if k.endswith("_xyz") or k in {"gauges", "rulers", "panels", "dots"}
        }
        return info | {
            "witness_pixels": map_pixels(scene, cam, probes),
            "size_px": [scene.render.resolution_x, scene.render.resolution_y],
        }

    def finish(_root: Path, images: list[RenderedCapture]) -> Record:
        return {
            "stage": req.stage,
            "authored_layout": fixture,
            "captures": [
                {
                    "variant": i.capture.variant,
                    "view": i.capture.view.id,
                    "path": i.capture.relative_path.as_posix(),
                    "sha256": i.sha256,
                    "findings": i.findings,
                }
                for i in images
            ],
        }

    return CaptureSession(prepare, inspect, finish_pool=finish)
