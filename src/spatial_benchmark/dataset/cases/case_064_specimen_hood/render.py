"""Render native CPU camera defocus and the mechanically keyed protective hood."""

from math import pi, radians
from pathlib import Path

import bpy
from bpy.types import Material, Object, Scene
from bpy_extras.object_utils import world_to_camera_view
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

from .layout import role_state

P2 = tuple[float, float]
P3 = tuple[float, float, float]
Box = tuple[float, float, float, float]
Mats = dict[str, Material]

COLORS = {
    "timber0": (0.27, 0.18, 0.114),
    "timber1": (0.243, 0.155, 0.098),
    "timber2": (0.300, 0.202, 0.131),
    "metal": (0.317, 0.354, 0.334),
    "gasket": (0.057, 0.073, 0.065),
    "well": (0.124, 0.178, 0.148),
    "bed": (0.100, 0.127, 0.107),
    "ivory": (0.752, 0.702, 0.521),
    "checker": (0.008, 0.013, 0.012),
    "brass": (0.644, 0.441, 0.173),
    "steel": (0.510, 0.551, 0.526),
    "red": (0.62, 0.105, 0.067),
    "hood": (0.22, 0.308, 0.247),
    "low_pad": (0.121, 0.196, 0.161),
    "spare": (0.166, 0.226, 0.267),
}

APERTURE = 22.0
CAM_TOP = 0.25


def material_bank() -> Mats:
    result = {}
    for key, color in COLORS.items():
        mat = bpy.data.materials.new(key)
        mat.use_nodes = True
        nodes = mat.node_tree.nodes
        shader = nodes["Principled BSDF"]
        shader.inputs["Base Color"].default_value = (*color, 1)
        shader.inputs["Roughness"].default_value = 0.75
        if key in ("steel", "metal", "brass", "hood", "spare"):
            shader.inputs["Metallic"].default_value = 0.3
            shader.inputs["Roughness"].default_value = 0.52
        if key.startswith("timber") or key in ("ivory", "bed"):
            wood = key.startswith("timber")
            uv = nodes.new("ShaderNodeTexCoord")
            s = nodes.new("ShaderNodeVectorMath")
            s.operation = "MULTIPLY"
            s.inputs[1].default_value = (10, 0.36, 1) if wood else (1, 1, 1)
            noise = nodes.new("ShaderNodeTexNoise")
            noise.inputs["Scale"].default_value = 130 if wood else 410
            ramp = nodes.new("ShaderNodeValToRGB")
            for q, f in zip(
                ramp.color_ramp.elements,
                (0.75, 1.13) if wood else (0.9, 1.08),
                strict=True,
            ):
                q.color = (*(v * f for v in color), 1)
            links = mat.node_tree.links
            links.new(uv.outputs["Object"], s.inputs[0])
            links.new(s.outputs[0], noise.inputs["Vector"])
            links.new(noise.outputs["Fac"], ramp.inputs[0])
            links.new(ramp.outputs["Color"], shader.inputs["Base Color"])
        result[key] = mat
    return result


def block(
    name: str, r: Box, top: float, height: float, mat: Material, edge: float = 0
) -> Object:
    x, y, u, v = r
    return cube(
        name,
        ((x + u) / 2, (y + v) / 2, top - height / 2),
        (u - x, v - y, height),
        mat,
        edge,
    )


def label(
    value: str, point: P3, font_size: float, mat: Material, angle: float = 0
) -> None:
    data = bpy.data.curves.new(value, "FONT")
    data.body, data.size = value, font_size
    data.align_x = data.align_y = "CENTER"
    item = bpy.data.objects.new(value, data)
    item.location = point
    item.rotation_euler.x = angle
    bpy.context.collection.objects.link(item)
    data.materials.append(mat)


def marker(x: float, y: float, z: float, brass: bool, m: Mats) -> P3:
    if brass:
        cylinder(
            "Round brass well datum", (x, y, z - 0.0003), 0.00245, 0.0007, m["brass"]
        )
        cylinder(
            "Inset round datum bore",
            (x, y, z + 0.00008),
            0.00092,
            0.00011,
            m["checker"],
        )
    else:
        block(
            "Square steel well datum",
            (x - 0.0022, y - 0.0022, x + 0.0022, y + 0.0022),
            z,
            0.0008,
            m["steel"],
            0.00018,
        )
        block(
            "Square datum screw slot",
            (x - 0.0014, y - 0.00015, x + 0.0014, y + 0.00015),
            z + 0.00006,
            0.0001,
            m["checker"],
        )
    return x, y, z


def line_mark(x: float, y: float, z: float, length: float, m: Mats) -> None:
    block(
        "Small physical deck engraving",
        (x - 0.00018, y, x + 0.00018, y + length),
        z,
        0.00011,
        m["steel"],
    )


def marks(x: float, y: float, z: float, m: Mats) -> None:
    for i in range(10):
        line_mark(x + i * 0.01, y, z, 0.0015 if i % 2 else 0.0027, m)
    line_mark(x + 0.093, y, z, 0.0027, m)


def checkered_surface(name: str, x: float, y: float, z: float, m: Mats) -> P3:
    s = 0.00088
    verts = []
    faces = []
    for i in range(10):
        for j in range(6):
            if (i + j) % 2 == 0:
                continue
            u, v = x + (i - 5) * s, y + (j - 3) * s
            index = len(verts)
            verts.extend([(u, v, z), (u + s, v, z), (u + s, v + s, z), (u, v + s, z)])
            faces.append(tuple(range(index, index + 4)))
    data = bpy.data.meshes.new(name)
    data.from_pydata(verts, [], faces)
    data.update()
    obj = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(obj)
    data.materials.append(m["checker"])
    return x, y, z


def exposure(node: Record, role: int, m: Mats) -> Record:
    chart = node["witness_groups"][str(role)]
    scale = node["unit_mm"] * 0.001
    width, height = node["width"] * scale, node["height"] * scale
    reference_z = {name: node[name + "_z"] * scale for name in ("high", "low")}
    gauge = {}
    block(
        "Optical reference frame",
        (-0.085, 0.030, 0.085, 0.066),
        0.001,
        0.015,
        m["well"],
        0.002,
    )
    for i, (key, caption) in enumerate((("high", "UPPER"), ("low", "LOWER"))):
        x = -0.066 if i == 0 else 0.021
        y = 0.0445
        z = reference_z[key]
        block(
            "Opaque stepped witness carrier",
            (x - 0.009, y - 0.0059, x + 0.009, y + 0.0059),
            z - 0.00055,
            z + 0.001,
            m["gasket"],
            0.001,
        )
        block(
            "Known-plane ceramic checker plate",
            (x - 0.0082, y - 0.0055, x + 0.0082, y + 0.0055),
            z,
            0.0012,
            m["ivory"],
            0.00045,
        )
        specimen = checkered_surface(
            "Same ceramic checker on the reference surface", x, y, z + 0.000045, m
        )
        plaque_z = 0.0145
        block(
            "Calibrated engraved height-label plate",
            (x + 0.010, y - 0.0068, x + 0.045, y + 0.0068),
            plaque_z,
            0.014,
            m["well"],
            0.0007,
        )
        label(caption, (x + 0.0275, y, plaque_z + 0.00012), 0.00535, m["ivory"])
        gauge[key] = {"checker_xyz": specimen, "z_m": z}
    block(
        "Fixed reference title bridge",
        (-0.048, 0.055, 0.048, 0.066),
        0.0145,
        0.015,
        m["well"],
        0.0011,
    )
    label("FOCUS REFERENCES", (0, 0.0605, 0.0147), 0.0051, m["ivory"])
    tiles = {}
    for i, key in enumerate(chart["samples"]):
        left = -0.105 if i == 0 else 0.012
        bottom = -0.048
        xref, yref = left, bottom + height + 0.006
        front = bottom + height
        block(
            "Low opaque bed beneath both riser choices",
            (left - 0.008, bottom - 0.010, left + width + 0.008, front + 0.008),
            0.000,
            0.008,
            m["bed"],
            0.001,
        )
        for a, b in (
            (left - 0.009, left - 0.0006),
            (left + width + 0.0006, left + width + 0.009),
        ):
            block(
                "Opaque side mask outside the seating box",
                (a, bottom - 0.008, b, front + 0.008),
                0.026,
                0.026,
                m["well"],
                0.0014,
            )
        for a, b in (
            (bottom - 0.010, bottom - 0.0006),
            (front + 0.0006, front + 0.009),
        ):
            block(
                "Opaque transverse support outside the seating box",
                (left - 0.006, a, left + width + 0.006, b),
                0.026,
                0.026,
                m["well"],
                0.0013,
            )
        a = marker(xref, yref, 0.0261, True, m)
        b = marker(xref + width, yref, 0.0261, False, m)
        marks(left, bottom - 0.0051, 0.0262, m)
        top = 0.0145
        xc = left + width / 2
        block(
            "Embossed brass specimen identity",
            (xc - 0.0095, bottom - 0.022, xc + 0.0095, bottom - 0.010),
            top,
            0.0155,
            m["brass"],
            0.0008,
        )
        label(key, (xc, bottom - 0.0157, top + 0.00012), 0.0084, m["checker"])
        data = node["specimens"][key]
        x, y = left + data["center"][0] * scale, bottom + data["center"][1] * scale
        r, z = data["radius"] * scale, reference_z[data["level"]]
        cylinder(
            "Hidden riser below the ceramic specimen",
            (x, y, (z - 0.0012) / 2),
            r - 0.00065,
            z - 0.0012,
            m["bed"],
        )
        cylinder(
            "Entire round enamel specimen", (x, y, z - 0.0006), r, 0.0012, m["ivory"]
        )
        target = checkered_surface(
            "Same check width on the tested specimen", x, y, z + 0.000045, m
        )
        tiles[key] = {
            "checker_xyz": target,
            "datum_xyz": [a, b],
            "extrema_xyz": [(x - r, y, z), (x + r, y, z), (x, y - r, z), (x, y + r, z)],
            "well_corners_xyz": [
                (u, v, 0.000)
                for u, v in (
                    (left, bottom),
                    (left + width, bottom),
                    (left + width, front),
                    (left, front),
                )
            ],
            "level": data["level"],
            "radius_m": r,
        }
    return {
        "focus_m": reference_z[chart["focus"]],
        "references": gauge,
        "specimens": tiles,
        "focus": chart["focus"],
    }


def actual_hood(node: Record, hood_color: str, spare: bool, m: Mats) -> Record:
    m_unit = node["unit_mm"] * 0.001
    p0 = -node["width"] * m_unit / 2
    p1 = -p0
    y0 = -node["height"] * m_unit / 2
    y1 = -y0
    depth = (
        node["spare"]["ceiling_break"] if spare else node["ceiling_break"]
    ) * m_unit
    low, high = (node[n] * m_unit for n in ("low_ceiling", "high_ceiling"))
    split = p0 + depth
    roof_top = 0.035
    skirt = 0.0035
    block(
        "Physical open hood top",
        (p0, y0, p1, y1),
        roof_top,
        roof_top - high,
        m[hood_color],
        0.00033,
    )
    block(
        "Positive-depth depressed shelf",
        (p0 + skirt, y0, split, y1),
        high,
        high - low,
        m["low_pad"],
        0.00012,
    )
    for a, b in ((p0, p0 + skirt), (p1 - skirt, p1)):
        block(
            "Rigid full-length hood skirt",
            (a, y0, b, y1),
            high,
            high,
            m[hood_color],
            0.0002,
        )
    if spare:
        r = node["spare"]["lug_diameter"] * m_unit / 2
        z = 0.007
        lug = cylinder(
            "Wide round replacement locking boss",
            (p0 - 0.0024, -0.028, z),
            r,
            0.014,
            m["brass"],
        )
        lug.rotation_euler.x = pi / 2
        stub = cylinder(
            "Round spare boss inset",
            (p0 - 0.0024, -0.0352, z),
            r * 0.46,
            0.0005,
            m["gasket"],
        )
        stub.rotation_euler.x = pi / 2
    else:
        key = node["hood_key"]
        ax, bx = (p0 + k * m_unit for k in key["x_span"])
        ay, by = (y0 + k * m_unit for k in key["y_span"])
        block(
            "Red rectangular locating tongue",
            (ax, ay, bx, by),
            key["top"] * m_unit,
            (key["top"] - key["bottom"]) * m_unit,
            m["red"],
            0.00017,
        )
    return {
        "step_xyz": (split, y0, low),
        "profile_low_xyz": ((p0 + skirt, y0, low), (split, y0, low)),
        "profile_high_xyz": ((split, y0, high), (p1 - skirt, y0, high)),
        "datum_xyz": ((p0, y0, 0), (p1, y0, 0)),
        "low_roof_m": low,
        "high_roof_m": high,
        "step_m": depth,
        "key_xyz": (p0 - 0.0025, -0.008, 0.004),
        "roof_probe_xyz": ((p0 + 0.012, 0, 0.001), (p1 - 0.012, 0, 0.001)),
        "spare": spare,
    }


def section(node: Record, role: int, m: Mats) -> Record:
    spare = role == 5
    work = actual_hood(node, "spare" if spare else "hood", spare, m)
    block(
        "Separate hood-support block",
        (-0.075, -0.040, 0.075, 0.046),
        0,
        0.010,
        m["metal"],
        0.0013,
    )
    if spare:
        block(
            "Reused folded inspection mat",
            (-0.083, 0.041, 0.086, 0.096),
            -0.0002,
            0.011,
            m["well"],
            0.0014,
        )
    else:
        probes = {}
        u = node["unit_mm"] * 0.001
        for x, k, text in ((-0.064, "high", "UPPER"), (0.064, "low", "LOWER")):
            z = node[k + "_z"] * u
            y = -0.027
            block(
                "Reference level upright",
                (x - 0.00175, y - 0.003, x + 0.00175, y + 0.004),
                z - 0.0011,
                z,
                m["steel"],
                0.00030,
            )
            block(
                "Equal plane reference gauge cap",
                (x - 0.008, y - 0.005, x + 0.008, y + 0.004),
                z,
                0.0012,
                m["brass"] if k == "high" else m["steel"],
                0.0002,
            )
            block(
                "Front face of the gauge flag",
                (x - 0.0095, y - 0.002, x + 0.0095, y),
                z + 0.0073,
                0.0060,
                m["well"],
                0.0003,
            )
            label(text, (x, y - 0.00215, z + 0.0037), 0.00335, m["ivory"], pi / 2)
            probes[k] = {"xyz": (x, y - 0.005, z), "z_m": z}
        work["refs"] = probes
    return work


def cut(obj: Object, tool: Object) -> None:
    bpy.context.view_layer.objects.active = obj
    mod = obj.modifiers.new("Solid socket clearance cut", "BOOLEAN")
    mod.operation, mod.solver, mod.object = "DIFFERENCE", "EXACT", tool
    bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.data.objects.remove(tool, do_unlink=True)


def adapter(node: Record, m: Mats) -> Record:
    u = node["unit_mm"] * 0.001
    w, h = node["width"] * u, node["height"] * u
    x0, y0 = -w / 2, -h / 2
    top = 0.008
    brace = block(
        "Solid reversible adapter body",
        (x0 - 0.014, y0 - 0.010, -x0 + 0.014, -y0 + 0.010),
        top,
        0.014,
        m["well"],
        0,
    )
    block(
        "Empty matte dummy well matching the real footprint",
        (x0 + 0.006, y0 + 0.006, -x0 - 0.006, -y0 - 0.006),
        top + 0.0009,
        0.0023,
        m["bed"],
        0.0011,
    )
    guides = [
        block(
            "Adapter seating edge",
            (a, y0, b, -y0),
            top + 0.0021,
            0.0030,
            m["metal"],
            0.00055,
        )
        for a, b in ((x0, x0 + 0.0036), (-x0 - 0.0036, -x0))
    ]
    socket = node["adapter_socket"]
    xx = socket["x_span"]
    if node["well_key"] == "steel":
        xx = [node["width"] - v for v in reversed(xx)]
    a, b = (x0 + v * u for v in xx)
    p, q = (y0 + v * u for v in socket["y_span"])
    wall = block(
        "Red anodized socket mouth and positive-depth fixture",
        (a - 0.0018, p - 0.0018, b + 0.0018, q + 0.0018),
        top + 0.0012,
        0.009,
        m["red"],
    )
    guide = guides[0] if node["well_key"] == "brass" else guides[1]
    for piece in (wall, brace, guide):
        bit = block(
            "Machined empty rectangle", (a, p, b, q), top + 0.008, 0.020, m["checker"]
        )
        cut(piece, bit)
    datum = [
        marker(x, -y0 + 0.005, top + 0.0002, i == 0, m) for i, x in enumerate((x0, -x0))
    ]
    for i, x in enumerate((x0, -x0)):
        marker(x, y0 - 0.006, top + 0.0002, i == 0, m)
    marks(x0, y0 - 0.0048, top + 0.0002, m)
    block(
        "Fixed adapter identification plaque",
        (-0.024, y0 - 0.021, 0.024, y0 - 0.010),
        top - 0.003,
        0.008,
        m["well"],
        0.001,
    )
    label("WELL ADAPTER", (0, y0 - 0.015, top - 0.0028), 0.00425, m["ivory"])
    return {
        "datum_xyz": datum,
        "socket_xyz": ((a, p, top + 0.0012), (b, q, top + 0.0012)),
        "socket_ray_xyz": ((a + b) / 2, (p + q) / 2, top + 0.022),
        "socket_clear_span_m": [b - a, q - p],
        "side": node["well_key"],
    }


def surroundings(role: int, m: Mats, dress: bool) -> None:
    for i in range(-8, 9):
        x = i * 0.034
        p = block(
            "Rubbed timber bench planks",
            (x - 0.0168, -0.13 if role in (3, 5) else -0.38, x + 0.0168, 0.38),
            -0.011,
            0.021,
            m[f"timber{i % 3}"],
            0.00065,
        )
        p.rotation_euler.z = 0.013
    if role in (3, 5):
        block(
            "Raised rear repair bench edge",
            (-0.25, 0.075, 0.25, 0.085),
            0.072,
            0.088,
            m["timber0"],
            0.0010,
        )
    if not dress:
        return
    if role in (1, 2):
        x, y = -0.104, 0.052
        shaft = block(
            "Idle small brass inspection brush ferrule",
            (x - 0.0015, y - 0.003, x + 0.0015, y + 0.017),
            -0.006,
            0.004,
            m["brass"],
            0.0006,
        )
        shaft.rotation_euler.z = 0.30
        block(
            "Idle inspection brush handle",
            (x - 0.0025, y - 0.018, x + 0.0025, y - 0.0020),
            -0.004,
            0.006,
            m["gasket"],
            0.001,
        )
    if role == 5:
        block(
            "Spare hood wall-rack clamp",
            (-0.076, 0.015, -0.065, 0.048),
            0.008,
            0.012,
            m["gasket"],
            0.0013,
        )
        block(
            "Spare hood wall-rack clamp",
            (0.061, 0.014, 0.071, 0.043),
            0.008,
            0.012,
            m["gasket"],
            0.0012,
        )


def shot(role: int, phy: Record, name: str) -> Object:
    if role in (1, 2):
        there = (0, 0.002, CAM_TOP)
        target = (0, 0.002, 0)
        width = 0.243
    elif role == 3:
        there = (0, -0.3, 0.024)
        target = (0, 0.0, 0.024)
        width = 0.161
    elif role == 4:
        there = (0, -0.003, CAM_TOP)
        target = (0, -0.003, 0)
        width = 0.151
    else:
        there = (-0.045, -0.28, 0.080)
        target = (0, 0.012, 0.027)
        width = 0.174
    cam = g.perspective(there, target, 52)
    cam.name = name
    cam.data.type = "ORTHO"
    cam.data.sensor_fit = "HORIZONTAL"
    cam.data.ortho_scale = width
    if role in (1, 2):
        cam.data.dof.use_dof = True
        cam.data.dof.focus_distance = CAM_TOP - phy["focus_m"]
        cam.data.dof.aperture_fstop = APERTURE
        cam.data.dof.aperture_blades = 0
    return cam


def lighting(scene: Scene, role: int) -> None:
    scene.world.color = (0.071, 0.071, 0.071)
    angles = (
        (-3, -1, 0)
        if role in (1, 2)
        else (41, -17, 6)
        if role in (3, 5)
        else (18, -14, 8)
    )
    for name, strength, ang in (
        ("Inspection source", 2.12, angles),
        ("Ambient workshop fixture", 0.43, (1, 2, 0)),
    ):
        lamp = bpy.data.lights.new(name, "SUN")
        lamp.energy = strength
        lamp.angle = radians(5) if role in (1, 2) else 0
        item = bpy.data.objects.new(name, lamp)
        item.rotation_euler = tuple(map(radians, ang))
        bpy.context.collection.objects.link(item)
    scene.cycles.diffuse_bounces = 0
    scene.cycles.glossy_bounces = 0


def project(
    sc: Scene, cam: Object, key: str, value: Record | list | tuple
) -> Record | list:
    if isinstance(value, dict):
        return {
            k: project(sc, cam, k, v) if isinstance(v, (dict, list, tuple)) else v
            for k, v in value.items()
        }
    if (
        (key == "xyz" or key.endswith("_xyz"))
        and len(value) == 3
        and all(type(v) in (int, float) for v in value)
    ):
        p = world_to_camera_view(sc, cam, Vector(value))
        return [
            round(p.x * sc.render.resolution_x, 6),
            round((1 - p.y) * sc.render.resolution_y, 6),
        ]
    return [
        project(sc, cam, key, v) if isinstance(v, (dict, list, tuple)) else v
        for v in value
    ]


def ray(sc: Scene, point: P3, direction: P3) -> Record:
    deps = bpy.context.evaluated_depsgraph_get()
    hit, p, _, _, o, _ = sc.ray_cast(deps, Vector(point), Vector(direction))
    if not hit:
        return {"hit": False}
    return {"hit": True, "name": o.name, "xyz": [round(float(t), 8) for t in p]}


def session(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    info = {}

    def prepare(cap: Capture) -> Scene:
        role, key = role_state(cap.variant, cap.view.id)
        node = layout["worlds"][key]
        sc = g.scene()
        g.configure_render(
            sc, preset.width, preset.height, preset.threads, preset.samples
        )
        sc.render.image_settings.color_mode = "RGB"
        if role in (1, 2):
            sc.cycles.use_denoising = False
        mats = material_bank()
        lighting(sc, role)
        surroundings(role, mats, request.extra_clutter or preset.background_clutter)
        core = (
            exposure(node, role, mats)
            if role in (1, 2)
            else adapter(node, mats)
            if role == 4
            else section(node, role, mats)
        )
        cam = shot(role, core, cap.view.name)
        info[cap.variant, cap.view.id] = core | {
            "role": role,
            "world": key,
            "size_px": [preset.width, preset.height],
            "device": sc.cycles.device,
            "engine": sc.render.engine,
            "dof": cam.data.dof.use_dof,
            "fstop": cam.data.dof.aperture_fstop if role in (1, 2) else None,
            "ortho_scale_m": cam.data.ortho_scale,
        }
        return sc

    def inspect(sc: Scene, cam: Object, cap: Capture) -> Record:
        evidence = info[cap.variant, cap.view.id]
        bpy.context.view_layer.update()
        role = evidence["role"]
        reports = {}
        if role in (3, 5):
            reports["roof_hits"] = [
                ray(sc, p, (0, 0, 1)) for p in evidence["roof_probe_xyz"]
            ]
        if role == 4:
            reports["socket_ray"] = ray(sc, evidence["socket_ray_xyz"], (0, 0, -1))
        return evidence | {
            "projections": project(sc, cam, "", evidence),
            "ray_witnesses": reports,
        }

    def finish(_pool: Path, items: list[RenderedCapture]) -> Record:
        return {
            "stage": request.stage,
            "authored_layout": layout,
            "captures": [
                {
                    "variant": i.capture.variant,
                    "view": i.capture.view.id,
                    "path": i.capture.relative_path.as_posix(),
                    "sha256": i.sha256,
                    "findings": i.findings,
                }
                for i in items
            ],
        }

    return CaptureSession(prepare, inspect, finish_pool=finish)
