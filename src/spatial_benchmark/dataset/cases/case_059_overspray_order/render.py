"""CPU Cycles views of cured pigment and complete opaque cover geometry."""

from math import hypot, radians
from pathlib import Path

import bpy
from bpy_extras.object_utils import world_to_camera_view
from bpy.types import Material, Scene, Object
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

from .geometry import COLORS as EAR_NAMES, SPRAY_OPENING, validate_physical
from .layout import role_state

Point2 = tuple[float, float]
Point3 = tuple[float, float, float]
Rect = tuple[float, float, float, float]
GRID_MARKS = ((0.42, 11.56), (15.56, 0.46), (14.89, 0.46), (15.683, 11.71))
COLORS = {
    "wood": (0.275, 0.189, 0.121),
    "wood_dark": (0.228, 0.147, 0.093),
    "body": (0.18, 0.254, 0.205),
    "tray": (0.176, 0.215, 0.172),
    "iron": (0.070, 0.092, 0.083),
    "rule": (0.62, 0.51, 0.30),
    "ink": (0.012, 0.020, 0.015),
    "ivory": (0.725, 0.67, 0.47),
    "paper": (0.76, 0.687, 0.494),
    "green": (0.231, 0.430, 0.211),
    "amber": (0.649, 0.441, 0.104),
    "rust": (0.537, 0.204, 0.108),
    "paint": (0.027, 0.316, 0.658),
    "aluminum": (0.53, 0.56, 0.46),
    "groove": (0.066, 0.092, 0.058),
    "blank_lines": (0.330, 0.297, 0.207),
    "paper_lines": (0.50, 0.457, 0.333),
    "green_lines": (0.061, 0.186, 0.063),
    "amber_lines": (0.376, 0.219, 0.077),
    "rust_lines": (0.292, 0.103, 0.063),
    "A": (0.58, 0.271, 0.128),
    "B": (0.263, 0.392, 0.163),
    "C": (0.435, 0.231, 0.163),
    "D": (0.33, 0.182, 0.296),
    "warm": (0.618, 0.547, 0.352),
}
EAR = [
    (0.0, 1.0),
    (0.82, 1.0),
    (1.0, 0.82),
    (1.0, 0.0),
    (0.14, 0.0),
    (0.14, 0.09),
    (0.0, 0.09),
]
HOLES = ((0.095, 0.84, 0.032), (0.235, 0.925, 0.023), (0.876, 0.196, 0.027))
SLOT = tuple(map(float, SPRAY_OPENING))


def perp(u: Point2) -> Point2:
    return -u[1], u[0]


def unit(u: Point2) -> Point2:
    n = hypot(*u)
    return u[0] / n, u[1] / n


def materials() -> dict[str, Material]:
    result = {}
    for name, color in COLORS.items():
        mat = bpy.data.materials.new(name)
        mat.use_nodes = True
        tree = mat.node_tree
        shader = tree.nodes["Principled BSDF"]
        shader.inputs["Base Color"].default_value = (*color, 1)
        shader.inputs["Roughness"].default_value = 0.66
        if name in {
            "wood",
            "wood_dark",
            "tray",
            "ivory",
            "paper",
            "green",
            "amber",
            "rust",
            "paint",
        }:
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


def text(value: str, p: Point3, size: float, mat: Material, rot: float = 0) -> Object:
    font = bpy.data.curves.new(value, "FONT")
    font.body = value
    font.size = size
    font.align_x = font.align_y = "CENTER"
    item = bpy.data.objects.new(value, font)
    item.location = p
    item.rotation_euler.z = rot
    bpy.context.collection.objects.link(item)
    item.data.materials.append(mat)

    return item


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


def bend(e: Rect, ox: float, oy: float, unit: float) -> Rect:
    a, b, c, d = e
    return ox + a * unit, oy + b * unit, ox + c * unit, oy + d * unit


def tile(
    name: str, bounds: Rect, roof: float, thick: float, mat: Material, edge: float = 0.0
) -> Object:
    x, y, u, v = bounds
    return cube(
        name,
        ((x + u) / 2, (y + v) / 2, roof - thick / 2),
        (u - x, v - y, thick),
        mat,
        edge,
    )


def steel_label(
    text_value: str,
    center: Point3,
    width: float,
    mats: dict[str, Material],
    size: float,
) -> None:
    x, y, z = center
    tile(
        "Engraved brass identity plaque",
        (x - width / 2, y - 0.012, x + width / 2, y + 0.012),
        z,
        0.004,
        mats["rule"],
        0.0007,
    )
    text(text_value, (x, y, z + 0.00015), size, mats["ink"])


def screw(x: float, y: float, z: float, mats: dict[str, Material], r: float) -> None:
    mark(x, y, z, r + 0.0015, mats["groove"])
    mark(x, y, z + 0.0002, r, mats["rule"])
    strip(
        "Cut screwdriver slot",
        (x - r * 0.71, y - r * 0.19),
        (x + r * 0.67, y + r * 0.23),
        0.0012,
        z + 0.0003,
        mats["groove"],
    )


def cut(target: Object, tool: Object) -> None:
    bpy.context.view_layer.objects.active = target
    boolean = target.modifiers.new("Machined clearance", "BOOLEAN")
    boolean.operation, boolean.solver, boolean.object = "DIFFERENCE", "EXACT", tool
    bpy.ops.object.modifier_apply(modifier=boolean.name)
    bpy.data.objects.remove(tool, do_unlink=True)


def shape(
    name: str, points: list[Point2], z: float, thickness: float, mat: Material
) -> Object:
    # This polygon is supplied in clockwise order in the physical chart.
    points = list(reversed(points))
    obj = polygon(name, points, z, mat)
    shell = obj.modifiers.new("Measured thickness", "SOLIDIFY")
    shell.thickness = thickness
    shell.offset = -1
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.modifier_apply(modifier=shell.name)
    return obj


def witness_item(
    ox: float,
    oy: float,
    w: float,
    h: float,
    z: float,
    mats: dict[str, Material],
    owner: str,
    index: int,
    painted: bool,
) -> Record:
    collar = owner == "collar"
    body = shape(
        "Same shaped diagnostic coupon and collar",
        [(ox + x * w, oy + y * h) for x, y in EAR],
        z,
        0.004 if collar else 0.002,
        mats["iron" if collar else "ivory"],
    )
    ax, ay, bx, by = SLOT
    surface = (ox + ax * w, oy + ay * h, ox + bx * w, oy + by * h)
    if collar:
        cut(
            body,
            tile(
                "Real spray opening cutter", surface, z + 0.012, 0.025, mats["groove"]
            ),
        )
    elif painted:
        # The surface of the cured paint is the actual common aperture
        # transferred to the first solid face along parallel vertical rays.
        tile(
            "Cured material pigment passed through the same aperture",
            surface,
            z + 0.00011,
            0.00011,
            mats["paint"],
        )
    else:
        a, b, c, d = surface
        edges = [((a, b), (c, b)), ((c, b), (c, d)), ((c, d), (a, d)), ((a, d), (a, b))]
        for u, v in edges:
            strip(
                "Hairline window plate abrasion",
                u,
                v,
                0.00032,
                z + 0.00008,
                mats["blank_lines"],
            )

    bores = []
    for x, y, r in HOLES:
        u, v = ox + x * w, oy + y * h
        tool = cylinder(
            "Actual keyed alignment bore", (u, v, z), r * w, 0.023, mats["groove"]
        )
        cut(body, tool)
        bores.append((u, v, z))
    for j in range(index + 1):
        mark(
            ox + 0.28 * w + 0.039 * j * w,
            oy + 0.119 * h,
            z + 0.00012,
            0.0019,
            mats[EAR_NAMES[index]],
        )
    if not collar:
        ref = (ox + 0.767 * w, oy + 0.087 * h, ox + 0.909 * w, oy + 0.143 * h)
        tile(
            "Permanent tab identity enamel",
            ref,
            z + 0.00015,
            0.00025,
            mats["warm" if owner == "print" else owner],
            0.00007,
        )
    return {
        "outline_xyz": [(ox + x * w, oy + y * h, z) for x, y in EAR],
        "bores_xyz": bores,
        "window_xyz": [(surface[0], surface[1], z), (surface[2], surface[3], z)],
        "center_xyz": ((surface[0] + surface[2]) / 2, (surface[1] + surface[3]) / 2, z),
        "reference_xyz": (ox + 0.48 * w, oy + 0.124 * h, z),
        "z": z,
    }


def witness(node: Record, role: int, mats: dict[str, Material]) -> Record:
    name = EAR_NAMES[role - 1]
    transfer = validate_physical(node)[name]
    top = transfer["top_surface"]
    w = node["unit_mm"] * 0.001 * 1.30
    h = node["unit_mm"] * 0.001 * 1.12
    tile(
        "Whole diagnostic inspection carrier",
        (-0.177, -0.128, 0.177, 0.122),
        0.028,
        0.022,
        mats["body"],
        0.004,
    )
    tile(
        "Silicone anti-slip board",
        (-0.168, -0.120, 0.168, 0.114),
        0.029,
        0.0012,
        mats["tray"],
        0.001,
    )
    records = {}
    for tag, x in (("print", -0.144), (name, 0.041)):
        tile(
            "Separate inspection platform",
            (x - 0.008, -0.108, x + w + 0.010, 0.042),
            0.037,
            0.009,
            mats["aluminum"],
            0.0023,
        )
        steel_label(
            "PRINT EAR" if tag == "print" else name.upper() + " COVER",
            (x + w / 2, 0.026, 0.042),
            0.089,
            mats,
            0.0083,
        )
        records[tag] = witness_item(
            x, -0.090, w, h, 0.040, mats, tag, role - 1, top == tag
        )
        screw(x - 0.004, -0.101, 0.039, mats, 0.0028)
        screw(x + w + 0.004, -0.101, 0.039, mats, 0.0028)
    records["collar"] = witness_item(
        -0.052, 0.028, w, h, 0.034, mats, "collar", role - 1, False
    )
    steel_label("SPRAY COLLAR", (-0.112, 0.085, 0.036), 0.091, mats, 0.0082)
    for x, y in ((-0.166, -0.117), (0.166, -0.117), (-0.166, 0.110), (0.166, 0.110)):
        screw(x, y, 0.030, mats, 0.0041)
    return {
        "local_members": records,
        "paint_transfer": transfer,
        "cover_name": name,
        "opening_local": list(SLOT),
        "same_orthographic_scale": True,
    }


def rect_outline(rect: Rect, z: float) -> list[Point3]:
    a, b, c, d = rect
    return [(a, b, z), (c, b, z), (c, d, z), (a, d, z)]


def frame(
    ox: float, oy: float, step: float, mats: dict[str, Material], z: float
) -> Record:
    tile(
        "Beveled plate fixture frame",
        bend((-0.45, -0.43, 16.45, 12.43), ox, oy, step),
        z - 0.002,
        0.028,
        mats["body"],
        0.007,
    )
    tile(
        "Opaque grid board on a common plane",
        bend((0, 0, 16, 12), ox, oy, step),
        z - 0.001,
        0.008,
        mats["tray"],
        0.0015,
    )
    keys = []
    for i, (x, y) in enumerate(GRID_MARKS):
        u, v = ox + x * step, oy + y * step
        if i < 3:
            screw(u, v, z + 0.0028, mats, 0.0125)
        else:
            tile(
                "False-round alignment prohibited by the keyed tab",
                (u - 0.011, v - 0.010, u + 0.011, v + 0.010),
                z + 0.003,
                0.004,
                mats["groove"],
                0.001,
            )
        keys.append((u, v, z + 0.003))
    return {
        "keys_xyz": keys,
        "grid_indices": [list(t) for t in GRID_MARKS],
        "unit_m": step,
        "outer_trace_xyz": rect_outline(bend((0, 0, 16, 12), ox, oy, step), z),
    }


def thin_grid(
    ox: float, oy: float, step: float, cover: list[Rect], z: float, mat: Material
) -> None:
    for rect in cover:
        a, b, c, d = rect
        for i in range(1, 16):
            x = ox + i * step
            if a < x < c:
                strip(
                    "Engraved column grid",
                    (x, b),
                    (x, d),
                    0.0042 if i % 4 == 0 else 0.0027,
                    z,
                    mat,
                )
        for j in range(1, 12):
            y = oy + j * step
            if b < y < d:
                strip(
                    "Engraved row grid",
                    (a, y),
                    (c, y),
                    0.0042 if j % 4 == 0 else 0.0027,
                    z,
                    mat,
                )


def cover_piece(name: str, rects: list[Rect], z: float, mat: Material) -> Object:
    # A single opaque sheet is partitioned only for mesh construction.
    # Welded cell triangles have no openings or overlap at the neck.
    xs = sorted({v for a, _, c, _ in rects for v in (a, c)})
    ys = sorted({v for _, b, _, d in rects for v in (b, d)})
    verts = [(x, y, z) for x in xs for y in ys]
    faces = []
    n = len(ys)
    for i in range(len(xs) - 1):
        for j in range(n - 1):
            mid = ((xs[i] + xs[i + 1]) / 2, (ys[j] + ys[j + 1]) / 2)
            if any(a <= mid[0] <= c and b <= mid[1] <= d for a, b, c, d in rects):
                k = i * n + j
                faces.append((k, k + n, k + n + 1, k + 1))
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    ob = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(ob)
    ob.data.materials.append(mat)
    solid = ob.modifiers.new("Opaque plate thickness", "SOLIDIFY")
    solid.thickness = 0.0025
    solid.offset = -1
    return ob


def plate_survey(node: Record, mats: dict[str, Material]) -> Record:
    z = 0.046
    step = node["unit_mm"] * 0.001
    slots = {}
    for i, name in enumerate(("amber", "rust", "green")):
        base = 1.455 * (i - 1)
        ox, oy = base - 8 * step, -6 * step
        geometry = frame(ox, oy, step, mats, z)
        main = bend(tuple(node["cover_footprints"][name]), ox, oy, step)
        neck = bend(tuple(node["ear_layouts"][name]["neck"]), ox, oy, step)
        ear = bend(tuple(node["ear_layouts"][name]["witness"]), ox, oy, step)
        rects = [main, neck, ear]
        thin_grid(
            ox,
            oy,
            step,
            [bend((0, 0, 16, 12), ox, oy, step)],
            z - 0.0009,
            mats["blank_lines"],
        )
        cover_piece(
            "Actual cleaned opaque " + name + " cover", rects, z + 0.0035, mats[name]
        )
        thin_grid(ox, oy, step, rects, z + 0.00365, mats[name + "_lines"])
        tile(
            "Opaque cover nameplate",
            (base - 0.160, -0.596, base + 0.160, -0.522),
            0.037,
            0.009,
            mats["rule"],
            0.001,
        )
        text(name.upper(), (base, -0.559, 0.0372), 0.048, mats["ink"])
        n = EAR_NAMES.index(name) + 1
        x, y, c, d = ear
        for j in range(n):
            mark(
                (x + c) / 2 + (j - (n - 1) / 2) * 0.017,
                (y + d) / 2,
                z + 0.00373,
                0.0039,
                mats["groove"],
            )
        slots[name] = geometry | {
            "rects_xyz": [rect_outline(r, z + 0.0035) for r in rects],
            "color_name": name,
        }
    return {"covers": slots, "opacity": True}


def printed_paper(
    data: Record,
    ox: float,
    oy: float,
    z: float,
    scale: float,
    mats: dict[str, Material],
) -> Record:
    corners = rect_outline(bend((0.10, 0.10, 15.90, 11.90), ox, oy, scale), z)
    foil = polygon(
        "Fresh laid paper in the same physical registration",
        [(x, y) for x, y, _ in corners],
        z,
        mats["paper"],
    )
    uv = foil.data.uv_layers.new(name="Physical print chart")
    for loop in foil.data.loops:
        p = foil.data.vertices[loop.vertex_index].co
        uv.data[loop.index].uv = ((p.x - ox) / scale, (p.y - oy) / scale)
    tree = foil.data.materials[0].node_tree
    xy = tree.nodes.new("ShaderNodeUVMap")
    xy.uv_map = uv.name
    ink = None
    marks = {}
    for letter, (x, y, r) in data["medallions"].items():
        d = tree.nodes.new("ShaderNodeVectorMath")
        d.operation = "DISTANCE"
        d.inputs[1].default_value = (x, y, 0)
        tree.links.new(xy.outputs[0], d.inputs[0])
        detect = tree.nodes.new("ShaderNodeMath")
        detect.operation = "LESS_THAN"
        detect.inputs[1].default_value = r
        tree.links.new(d.outputs["Value"], detect.inputs[0])
        swatch = tree.nodes.new("ShaderNodeMixRGB")
        if ink is None:
            swatch.inputs[1].default_value = (*COLORS["paper"], 1)
        else:
            tree.links.new(ink, swatch.inputs[1])
        swatch.inputs[2].default_value = (*COLORS[letter], 1)
        tree.links.new(detect.outputs[0], swatch.inputs[0])
        ink = swatch.outputs[0]
        p = (ox + x * scale, oy + y * scale, z + 0.0002)
        text(letter, p, 0.044, mats["ivory"])
        marks[letter] = {
            "center_xyz": p,
            "radius_witness_xyz": (p[0] + r * scale, p[1], p[2]),
            "radius_grid": r,
        }
    tree.links.new(ink, tree.nodes["Principled BSDF"].inputs["Base Color"])
    return marks


def print_survey(node: Record, mats: dict[str, Material]) -> Record:
    z = 0.047
    step = node["unit_mm"] * 0.001
    ox, oy = -8 * step, -6 * step
    g = frame(ox, oy, step, mats, z)
    spots = printed_paper(node, ox, oy, z + 0.0015, step, mats)
    # Faint press lines go around the visible circles. The ink edge remains
    # the document's only contour where each medallion intersects a line.
    for i in range(1, 16):
        intervals = [(0.100, 11.90)]
        for x, y, r in node["medallions"].values():
            if abs(i - x) > r + 0.007:
                continue
            rv = ((r + 0.007) ** 2 - (i - x) ** 2) ** 0.5
            trimmed = []
            for a, b in intervals:
                if y - rv > a:
                    trimmed.append((a, min(b, y - rv)))
                if y + rv < b:
                    trimmed.append((max(a, y + rv), b))
            intervals = trimmed
        for a, b in intervals:
            if b > a:
                strip(
                    "Unprinted column grid",
                    (ox + i * step, oy + a * step),
                    (ox + i * step, oy + b * step),
                    0.0013,
                    z + 0.00165,
                    mats["paper_lines"],
                )
    for j in range(1, 12):
        intervals = [(0.100, 15.90)]
        for x, y, r in node["medallions"].values():
            if abs(j - y) > r + 0.007:
                continue
            rv = ((r + 0.007) ** 2 - (j - y) ** 2) ** 0.5
            trimmed = []
            for a, b in intervals:
                if x - rv > a:
                    trimmed.append((a, min(b, x - rv)))
                if x + rv < b:
                    trimmed.append((max(a, x + rv), b))
            intervals = trimmed
        for a, b in intervals:
            if b > a:
                strip(
                    "Unprinted row grid",
                    (ox + a * step, oy + j * step),
                    (ox + b * step, oy + j * step),
                    0.0013,
                    z + 0.00166,
                    mats["paper_lines"],
                )
    steel_label("FRESH MATCHING PRINT", (0, -0.552, 0.034), 0.380, mats, 0.024)
    return g | {"medallions": spots, "paper_unchanged": True}


def bench(role: int, mats: dict[str, Material], extras: bool) -> None:
    width = 0.097 if role < 4 else 0.445
    for i in range(-10, 12):
        slab = tile(
            "Broad wood bench",
            (width * (i - 0.488), -3, width * (i + 0.488), 3),
            -0.002,
            0.043,
            mats["wood"] if i % 2 else mats["wood_dark"],
            0.0014,
        )
        slab.rotation_euler.z = 0.014
    if extras and role in (1, 2, 3):
        p = tile(
            "Parked kit scribe",
            (0.166, 0.164, 0.218, 0.173),
            0.010,
            0.009,
            mats["rule"],
            0.002,
        )
        p.rotation_euler.z = 0.28
    if extras and role == 4:
        tile(
            "Long service counter end lip",
            (-2.21, -0.333, 2.21, -0.319),
            -0.001,
            0.018,
            mats["body"],
            0.003,
        )


def camera(role: int, name: str) -> Object:
    if role < 4:
        target = (0.002, 0.001, 0.038)
        yaw = (-5, 4, -4)[role - 1]
        width = 0.410
    elif role == 4:
        target = (0, -0.037, 0.047)
        yaw = 0
        width = 4.437
    else:
        target = (0, -0.027, 0.047)
        yaw = 0
        width = 1.600
    cam = g.perspective((target[0], target[1], target[2] + 4), target, 49)
    cam.rotation_euler = (0, 0, radians(yaw))
    cam.data.type = "ORTHO"
    cam.data.sensor_fit = "HORIZONTAL"
    cam.data.ortho_scale = width
    cam.name = name
    return cam


def lighting(scene: Scene, role: int) -> None:
    scene.world.color = (0.05, 0.05, 0.05)
    sun = bpy.data.lights.new("Axial skylight for positional survey", "SUN")
    sun.energy, sun.angle = (1.95 if role < 4 else 2.35), 0
    item = bpy.data.objects.new(sun.name, sun)
    bpy.context.collection.objects.link(item)
    scene.cycles.diffuse_bounces = 0
    scene.cycles.glossy_bounces = 0


def project(scene: Scene, cam: Object, value: Record | list | tuple) -> Record | list:
    if isinstance(value, dict):
        return {
            k: project(scene, cam, v) if isinstance(v, (dict, list, tuple)) else v
            for k, v in value.items()
        }
    if len(value) == 3 and all(isinstance(v, int | float) for v in value):
        p = world_to_camera_view(scene, cam, Vector(value))
        return [
            round(p.x * scene.render.resolution_x, 6),
            round((1 - p.y) * scene.render.resolution_y, 6),
        ]
    return [
        project(scene, cam, v) if isinstance(v, (dict, list, tuple)) else v
        for v in value
    ]


def session(layout: Record, req: RenderRequest, preset: RenderPreset) -> CaptureSession:
    captured = {}

    def prepare(cap: Capture) -> Scene:
        role, state = role_state(cap.variant, cap.view.id)
        node = layout["worlds"][state]
        sc = g.scene()
        g.configure_render(
            sc, preset.width, preset.height, preset.threads, preset.samples
        )
        sc.render.image_settings.color_mode = "RGB"
        mats = materials()
        lighting(sc, role)
        bench(role, mats, req.extra_clutter or preset.background_clutter)
        if role < 4:
            data = witness(node, role, mats)
        elif role == 4:
            data = plate_survey(node, mats)
        else:
            data = print_survey(node, mats)
        captured[cap.variant, cap.view.id] = data | {
            "role": role,
            "world": state,
            "device": sc.cycles.device,
            "engine": sc.render.engine,
            "axis": True,
        }
        camera(role, cap.view.name)
        return sc

    def inspect(scene: Scene, cam: Object, cap: Capture) -> Record:
        record = captured[cap.variant, cap.view.id]
        anchors = {
            k: v
            for k, v in record.items()
            if k.endswith("_xyz") or k in {"covers", "medallions", "local_members"}
        }
        return record | {
            "witness_pixels": project(scene, cam, anchors),
            "size_px": [scene.render.resolution_x, scene.render.resolution_y],
        }

    def finish(_root: Path, items: list[RenderedCapture]) -> Record:
        return {
            "stage": req.stage,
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
