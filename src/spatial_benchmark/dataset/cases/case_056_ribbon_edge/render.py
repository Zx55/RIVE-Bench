"""CPU studio captures of a finite fabric strip and its surveyed rim paths."""

from math import atan2, cos, pi, radians, sin
from pathlib import Path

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

from .geometry import MID_Z, cuff_rows, extended_mm, unit2
from .layout import role_state

Point3 = tuple[float, float, float]
Point2 = tuple[float, float]
AXLE_R = 0.016
THICK = 0.0012
Z = MID_Z * 0.001
Y_GREEN = 0.106
SHELL_R = 0.0788
COLORS = {
    "wood": (0.30, 0.226, 0.147),
    "wood_dark": (0.22, 0.172, 0.120),
    "steel": (0.28, 0.36, 0.36),
    "strut": (0.104, 0.17, 0.156),
    "body": (0.19, 0.29, 0.25),
    "aluminum": (0.56, 0.60, 0.53),
    "rule": (0.73, 0.59, 0.36),
    "ink": (0.005, 0.012, 0.009),
    "pale": (0.67, 0.65, 0.46),
    "cloth": (0.70, 0.635, 0.44),
    "green": (0.056, 0.45, 0.213),
    "groove": (0.051, 0.084, 0.055),
    "red": (0.54, 0.083, 0.037),
    "blue": (0.027, 0.24, 0.509),
    "gold": (0.61, 0.35, 0.09),
    "silver": (0.515, 0.61, 0.59),
    "tray": (0.329, 0.37, 0.29),
    "panel": (0.565, 0.56, 0.34),
}


def perp(u: Point2) -> Point2:
    return -u[1], u[0]


unit = unit2


def materials() -> dict[str, Material]:
    result = {}
    for name, color in COLORS.items():
        mat = bpy.data.materials.new(name)
        mat.use_nodes = True
        tree = mat.node_tree
        shader = tree.nodes["Principled BSDF"]
        shader.inputs["Base Color"].default_value = (*color, 1)
        shader.inputs["Roughness"].default_value = 0.66
        if name in ("ink", "rule"):
            shader.inputs["Specular IOR Level"].default_value = 0.12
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


def make_mesh(
    name: str,
    vertices: list[Point3],
    faces: list[tuple[int, ...]],
    paints: list[Material],
) -> Object:
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    for paint in paints:
        mesh.materials.append(paint)
    return obj


def cloth(
    rims: list[tuple[Point3, Point3]], mats: dict[str, Material], tag: bool
) -> Object:
    verts = []
    every = (0.0, 0.055, 0.945, 1.0) if tag else (0.0, 1.0)
    for a, b in rims:
        for t in every:
            verts.append(tuple(v + t * (w - v) for v, w in zip(a, b, strict=True)))
    n = len(every)
    faces = [
        (i * n + j, (i + 1) * n + j, (i + 1) * n + j + 1, i * n + j + 1)
        for i in range(len(rims) - 1)
        for j in range(n - 1)
    ]
    obj = make_mesh(
        "Finite canvas band", verts, faces, [mats["cloth"], mats["red"], mats["blue"]]
    )
    if tag:
        for face in obj.data.polygons:
            face.material_index = (1, 0, 2)[face.index % 3]
    for face in obj.data.polygons:
        face.use_smooth = True
    thick = obj.modifiers.new("Real cloth thickness", "SOLIDIFY")
    thick.thickness = THICK
    thick.offset = 0.0
    return obj


def straight_skin(
    a: float, b: float, z: float, w: float, mats: dict[str, Material]
) -> None:
    cloth([((x, w, z), (x, -w, z)) for x in (a, b)], mats, False)


def show_text(
    label: str, p: Point3, size: float, mat: Material, underside: bool = False
) -> None:
    obj = text(label, p, size, mat)
    if underside:
        obj.rotation_euler.x = pi


def slab(
    name: str,
    bounds: tuple[float, float, float, float],
    z: float,
    thickness: float,
    paint: Material,
    bevel: float = 0.002,
) -> Object:
    a, b, c, d = bounds
    return cube(
        name,
        ((a + b) / 2, (c + d) / 2, z - thickness / 2),
        (b - a, d - c, thickness),
        paint,
        bevel,
    )


def peg(name: str, p: Point3, r: float, h: float, mat: Material) -> Object:
    return cylinder(name, p, r, h, mat)


def key(
    x: float, z: float, side: int, mats: dict[str, Material], downward: bool = False
) -> Record:
    d = -1 if downward else 1
    # The transverse bar is fixed to the actual guide. Its central span
    # supports the cloth on the inward straight side of the seam.
    setback = 0.006 if side == 0 else -0.006
    cube(
        "Keyed full-width transverse mouth bar",
        (x + setback, 0, z - d * 0.007),
        (0.009, 0.235, 0.007),
        mats["aluminum"],
        0.0012,
    )
    cube(
        "Green keyed shoulder",
        (x, Y_GREEN, z + d * 0.002),
        (0.029, 0.024, 0.009),
        mats["green"],
        0.0019,
    )
    holes = []
    for dx in (0.0,) if side == 0 else (-0.006, 0.006):
        pos = (x + dx, Y_GREEN, z + d * 0.0067)
        peg("Matching mouth bore", pos, 0.0034, 0.0012, mats["groove"])
        holes.append(pos)
    for dx in (-0.006, 0.006):
        peg(
            "Plain side pair of screw holes",
            (x + dx, -0.090, z + d * 0.0009),
            0.0026,
            0.001,
            mats["ink"],
        )
    return {
        "green_xyz": (x, Y_GREEN, z + d * 0.0066),
        "holes_xyz": holes,
        "axis_xyz": (x, 0, z),
    }


def title(
    words: str,
    x: float,
    y: float,
    z: float,
    width: float,
    mats: dict[str, Material],
    down: bool = False,
    size: float = 0.020,
) -> None:
    d = -1 if down else 1
    cube(
        "Stamped hardware plaque",
        (x, y, z - d * 0.003),
        (width, 0.035, 0.006),
        mats["rule"],
        0.0018,
    )
    show_text(words, (x, y, z + d * 0.00017), size, mats["ink"], down)


def hood_normal(sign: int) -> Vector:
    return Vector((sign * 0.69, 0.74, 0.59)).normalized()


def face_badge(
    center: Point3,
    sign: int,
    width: float,
    height: float,
    items: list[tuple[str, float, float, float]],
    mats: dict[str, Material],
) -> list[Point3]:
    normal = hood_normal(sign)
    attitude = (-normal).to_track_quat("-Z", "Y")
    where = Vector(center)
    frame = cube(
        "Bracketed enamel caption plate",
        tuple(where - normal * 0.003),
        (width, height, 0.006),
        mats["rule"],
        0.0016,
    )
    frame.rotation_euler = attitude.to_euler()
    witness = []
    for value, x, y, size in items:
        at = tuple(where + attitude @ Vector((x, y, 0.00022)))
        ink = text(value, at, size, mats["ink"])
        ink.rotation_euler = attitude.to_euler()
        uid = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
        ink.data.font = bpy.data.fonts.get("DejaVuSans") or bpy.data.fonts.load(
            uid, check_existing=True
        )
        witness.append(at)
    return witness


def shoe(x: float, sign: int, width: float, mats: dict[str, Material]) -> None:
    # Only the outward semicircle of the return shoe occupies the band
    # curvature radius. There is no material on its upstream half. A
    # 16 mm central axle fits well under the whole twisted approach.
    begin = []
    faces = []
    count = 100
    for j in range(count + 1):
        angle = pi * j / count
        for r, y in (
            (SHELL_R, width),
            (SHELL_R, -width),
            (SHELL_R - 0.009, width),
            (SHELL_R - 0.009, -width),
        ):
            begin.append((x + sign * r * sin(angle), y, Z + r * cos(angle)))
    for j in range(count):
        k = j * 4
        for a, b in ((0, 1), (2, 3), (0, 2), (1, 3)):
            faces.append((k + a, k + b, k + 4 + b, k + 4 + a))
    faces.extend(
        [(0, 2, 3, 1), (4 * count, 4 * count + 1, 4 * count + 3, 4 * count + 2)]
    )
    make_mesh(
        "Open faced semicircular curved return shoe", begin, faces, [mats["steel"]]
    )
    hub = peg("Small safe center axle", (x, 0, Z), AXLE_R, 0.166, mats["aluminum"])
    hub.rotation_euler.x = pi / 2
    for y in (-0.074, 0.074):
        cube(
            "Return axle support safely outboard",
            (x, y, 0.113),
            (0.023, 0.016, 0.149),
            mats["body"],
            0.0025,
        )
        cube(
            "Return-fixing foot",
            (x, y, 0.044),
            (0.049, 0.029, 0.013),
            mats["body"],
            0.003,
        )
        peg("Axle head", (x, y, Z), 0.021, 0.008, mats["aluminum"]).rotation_euler.x = (
            pi / 2
        )


def hood(node: Record, side: int, mats: dict[str, Material]) -> Record:
    sign = 2 * side - 1
    x0 = node["straight_length"] * 0.001 if side else 0.0
    w = node["band_width"] * 0.0005
    r = node["return_radius"] * 0.001
    ext = extended_mm(node, side) * 0.001
    rows = [
        tuple(tuple(x * 0.001 for x in p) for p in pair)
        for pair in cuff_rows(node, side)
    ]
    base_x = sorted((x0 - sign * 0.188, x0 + sign * 0.259))
    slab(
        "Rigid inspection carriage",
        (*base_x, -0.139, 0.168),
        0.051,
        0.026,
        mats["body"],
        0.005,
    )
    slab(
        "Thin wood outside its band",
        (*base_x, -0.154, 0.183),
        0.028,
        0.014,
        mats["wood"],
        0.0026,
    )
    shoe(x0 + sign * ext, sign, w - 0.002, mats)
    cloth(rows, mats, True)
    high, low = Z + r, Z - r
    mouth_keys = {}
    word = str(node["return_lengths"][side])
    display = [
        (digit, -0.036 + 0.024 * i, -0.021, 0.029) for i, digit in enumerate(word)
    ]
    display.extend([("mm", 0.043, -0.022, 0.020), ("EDGE LENGTH", 0.0, 0.006, 0.015)])
    return_label = "LEFT RETURN" if side == 0 else "RIGHT RETURN"
    display.append((return_label, 0.0, 0.030, 0.017))
    sign_at = Vector((x0 + sign * 0.105, 0.184, 0.086))
    length_xyz = face_badge(tuple(sign_at), sign, 0.186, 0.093, display, mats)
    prop_at = sign_at - 0.034 * hood_normal(sign) - Vector((0, 0, 0.048))
    cube(
        "Bench bracket behind engraved length plate",
        tuple(prop_at),
        (0.026, 0.022, 0.052),
        mats["body"],
        0.0026,
    )
    for label, z in (("upper", high), ("lower", low)):
        d = x0 - sign * 0.245
        straight_skin(x0, d, z, w, mats)
        mouth_keys[label] = key(x0, z, side, mats)
        support = x0 - sign * 0.087
        cube(
            "Arm for stamped run identity plaque",
            (support, 0.125, z - 0.016),
            (0.046, 0.026, 0.023),
            mats["body"],
            0.003,
        )
        face_badge(
            (support, 0.122, z + 0.003),
            sign,
            0.078,
            0.031,
            [(label.capitalize(), 0, 0, 0.017)],
            mats,
        )

    # End-zone cover is wider than the canvas and makes the selected
    # survey independent from the remote clamping state.
    d1, d2 = sorted((x0 - sign * 0.201, x0 - sign * 0.258))
    slab(
        "Distant neutral service-bench cutout lip",
        (d1, d2, -0.098, 0.097),
        0.289,
        0.019,
        mats["body"],
        0.002,
    )
    witness = {}
    for label, row, dx in (
        ("upper", rows[0], sign * 0.006),
        ("lower", rows[-1], sign * 0.008),
    ):
        # A narrow search origin on the positive physical y-edge. Source
        # decoding uses the actual two local colors and green side pins.
        witness[label] = (x0 + dx, w - 0.002, row[0][2])
    return {
        "return_index": side,
        "edge_length_mm": node["return_lengths"][side],
        "edge_swap": node["swaps"][side],
        "extension_mm": ext * 1000,
        "tracer_gate_xyz": witness,
        "length_glyphs_xyz": length_xyz[:3],
        "keys": mouth_keys,
        "axial_hub_radius_m": AXLE_R,
        "shoe_radius_m": SHELL_R,
        "row_endpoints_m": [rows[0], rows[-1]],
        "mouth_complete": True,
    }


def rule_down(
    a: float, b: float, y: float, z: float, distance: int, mats: dict[str, Material]
) -> Record:
    # The known ruler face is physically on the underside of the survey
    # frame. Its figures are machined to read from below.
    cube(
        "Underside millimetre scale",
        ((a + b) / 2, y, z + 0.0025),
        (b - a + 0.023, 0.041, 0.005),
        mats["rule"],
        0.0006,
    )
    for i in range(0, distance + 1, 10):
        x = a + i * 0.001
        left = y + 0.017
        extent = 0.015 if i % 50 == 0 else 0.007
        strip(
            "Engraved underside scale tick",
            (x, left),
            (x, left - extent),
            0.00115,
            z - 0.00012,
            mats["ink"],
        )
        if i % 100 == 0 or i == distance:
            show_text(str(i), (x, y - 0.008, z - 0.00016), 0.013, mats["ink"], True)
    dots = []
    for x in (a, b):
        p = (x, y + 0.002, z - 0.00035)
        peg("Underside scale endpoint", p, 0.0043, 0.0009, mats["ink"])
        dots.append(p)
    return {"distance_mm": distance, "endpoints_xyz": dots}


def survey(node: Record, lower: bool, mats: dict[str, Material]) -> Record:
    gdir = -1 if lower else 1
    z = Z + node["return_radius"] * 0.001 * gdir
    size = node["straight_length"] * 0.001
    w = node["band_width"] * 0.0005
    # The sight opening is framed from the photographed side. The other
    # run is behind an opaque survey bed at this angle.
    cube(
        "Rigid neutral survey backboard",
        (size / 2, 0, z - gdir * 0.025),
        (size + 0.083, 0.299, 0.034),
        mats["body"],
        0.0055,
    )
    cube(
        "Level inset under continuous cloth",
        (size / 2, 0, z - gdir * 0.010),
        (size + 0.032, 0.277, 0.015),
        mats["tray"],
        0.0028,
    )
    straight_skin(0, size, z, w, mats)
    keys = [key(x, z, i, mats, lower) for i, x in enumerate((0, size))]
    for x in (0, size):
        sign = 1 if x else -1
        block = sorted((x + sign * 0.013, x + sign * 0.233))
        cube(
            "Opaque unenlightening outer hood",
            (sum(block) / 2, 0, z - gdir * 0.010),
            (block[1] - block[0], 0.260, 0.027),
            mats["body"],
            0.005,
        )
    y_ruler = 0.130 if lower else -0.104
    tape_rule = (
        rule_down(0, size, y_ruler, z - 0.001, node["straight_length"], mats)
        if lower
        else ruler(
            (0, y_ruler), (size, y_ruler), node["straight_length"], z + 0.001, mats
        )
    )
    title(
        "LOWER RUN" if lower else "UPPER RUN",
        size / 2,
        -0.100 if lower else 0.106,
        z + gdir * 0.001,
        0.202,
        mats,
        lower,
        size=0.021,
    )
    clasps = {}
    for code, (side, at) in node["lower_clasps" if lower else "upper_clasps"].items():
        x = at * 0.001
        sy = 1 - 2 * side
        y = sy * w
        cap = z + gdir * 0.0025
        cube(
            "Rim clasp fitted directly over its continuous edge",
            (x, y, z),
            (0.025, 0.023, 0.009),
            mats["silver" if lower else "gold"],
            0.0041,
        )
        peg(
            "Clasp center bore",
            (x, y, cap + gdir * 0.0024),
            0.0037,
            0.0015,
            mats["ink"],
        )
        show_text(
            code, (x, y + sy * 0.032, z + gdir * 0.0014), 0.024, mats["ink"], lower
        )
        clasps[code] = {
            "center_xyz": (x, y, cap + gdir * 0.0032),
            "run_edge": side,
            "at_mm": at,
        }
    return {
        "keys": keys,
        "rule": tape_rule,
        "clasps": clasps,
        "run": "lower" if lower else "upper",
        "flat_bank_visible": True,
        "straight_mm": node["straight_length"],
    }


def stock(node: Record, mats: dict[str, Material]) -> Record:
    a, b = -0.548, -0.548 + node["tape_length"] * 0.001
    cut = 0.045
    slab(
        "Bench for detached length gauge",
        (-0.621, 0.694, -0.18, 0.17),
        0.043,
        0.029,
        mats["body"],
        0.006,
    )
    slab(
        "Board liner",
        (-0.607, 0.680, -0.166, 0.153),
        0.045,
        0.006,
        mats["tray"],
        0.0025,
    )
    strip(
        "Finite free edging tape",
        (a, 0.012),
        (b, 0.012),
        0.037,
        cut + 0.004,
        mats["pale"],
    )
    for x in (a, b):
        cube(
            "Tape's measured end clamp",
            (x, 0.012, cut + 0.004),
            (0.014, 0.049, 0.008),
            mats["gold"],
            0.002,
        )
        strip(
            "Cut end witness ink",
            (x, -0.007),
            (x, 0.031),
            0.0021,
            cut + 0.0083,
            mats["ink"],
        )
    title("EDGING TAPE", 0.052, 0.096, 0.048, 0.190, mats, size=0.021)
    part = ruler((a, -0.076), (a + 1.2, -0.076), 1200, cut + 0.003, mats)
    return {
        "rule": part,
        "tape_ends_xyz": [(a, 0.012, cut + 0.0083), (b, 0.012, cut + 0.0083)],
        "tape_length_mm": node["tape_length"],
    }


def background(role: int, mats: dict[str, Material], clutter: bool) -> None:
    # The underside camera looks up at a neutral workshop ceiling. Other
    # views show only the common wood work area beyond the metal fixture.
    lower = role == 4
    base = 0.335 if lower else -0.038
    for i in range(-5, 7):
        cube(
            "Lined shop background",
            (i * 0.314, 0, base),
            (0.309, 4, 0.053),
            mats["wood" if i % 2 else "wood_dark"],
            0.0013,
        )
    if clutter and role in (1, 2):
        x = -0.15 if role == 1 else 1.10
        bolt(x, 0.225, 0.002, mats)
        offset = -0.226 if role == 1 else 1.178
        spare = cube(
            "Discarded gauge pencil",
            (offset, -0.206, 0.008),
            (0.113, 0.012, 0.012),
            mats["rule"],
            0.002,
        )
        spare.rotation_euler.z = 0.35


def light(scene: Scene, role: int) -> None:
    scene.world.color = (0.14, 0.14, 0.14)
    sign = -1 if role == 4 else 1
    p = 0.0 if role == 1 else 0.95 if role == 2 else 0.43
    if role in (1, 2):
        for at, power, size in (
            ((p - 0.49, 0.72, 1.33), 68, 1.16),
            ((p + 0.38, -0.54, 0.75), 42, 0.84),
        ):
            lamp = area(at, size, power)
            lamp.rotation_euler = (
                (Vector((p, 0, 0.17)) - lamp.location)
                .to_track_quat("-Z", "Y")
                .to_euler()
            )
    else:
        sun = bpy.data.lights.new("Uniform axial survey light", "SUN")
        sun.energy, sun.angle = 2.45, 0.0
        ob = bpy.data.objects.new(sun.name, sun)
        bpy.context.collection.objects.link(ob)
        if sign < 0:
            ob.rotation_euler.x = pi
        scene.cycles.diffuse_bounces = 0
        scene.cycles.glossy_bounces = 0


def camera(role: int, name: str, node: Record) -> Object:
    if role in (1, 2):
        sign = -1 if role == 1 else 1
        x0 = 0.0 if role == 1 else 0.95
        target = Vector((x0 + sign * 0.100, 0.010, 0.154))
        eye = target + 3 * hood_normal(sign)
        cam = g.perspective(tuple(eye), tuple(target), 50)
        width = 0.572
    else:
        target = (0.475, 0, Z) if role != 5 else (0.024, 0.002, 0.048)
        eye = (target[0], target[1], target[2] + (-3 if role == 4 else 3))
        cam = g.perspective(eye, target, 50)
        cam.rotation_euler = (
            pi if role == 4 else 0,
            0,
            radians(1.5 if role == 3 else -1.5 if role == 4 else -3),
        )
        width = 1.414 if role == 5 else 1.249
    cam.name = name
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = width
    cam.data.sensor_fit = "HORIZONTAL"
    return cam


def pixel(scene: Scene, cam: Object, value: Record | list | tuple) -> Record | list:
    if isinstance(value, dict):
        return {
            k: pixel(scene, cam, v) if isinstance(v, (dict, list, tuple)) else v
            for k, v in value.items()
        }
    if len(value) == 3 and all(isinstance(v, int | float) for v in value):
        q = world_to_camera_view(scene, cam, Vector(value))
        return [
            round(q.x * scene.render.resolution_x, 6),
            round((1 - q.y) * scene.render.resolution_y, 6),
        ]
    return [
        pixel(scene, cam, v) if isinstance(v, (dict, list, tuple)) else v for v in value
    ]


def session(
    fixture: Record, req: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    captures = {}

    def prepare(cap: Capture) -> Scene:
        role, state = role_state(cap.variant, cap.view.id)
        node = fixture["worlds"][state]
        scene = g.scene()
        g.configure_render(
            scene, preset.width, preset.height, preset.threads, preset.samples
        )
        scene.view_settings.view_transform = "AgX"
        if role in (1, 2):
            scene.view_settings.exposure = -0.38
        scene.render.image_settings.color_mode = "RGB"
        mats = materials()
        background(role, mats, req.extra_clutter or preset.background_clutter)
        light(scene, role)
        if role < 3:
            meta = hood(node, role - 1, mats)
        elif role < 5:
            meta = survey(node, role == 4, mats)
        else:
            meta = stock(node, mats)
        captures[cap.variant, cap.view.id] = meta | {
            "role": role,
            "world": state,
            "orthographic": True,
            "engine": scene.render.engine,
            "device": scene.cycles.device,
        }
        camera(role, cap.view.name, node)
        return scene

    def inspect(scene: Scene, cam: Object, cap: Capture) -> Record:
        info = captures[cap.variant, cap.view.id]
        probes = {
            k: v
            for k, v in info.items()
            if k.endswith("_xyz") or k in {"keys", "rule", "clasps"}
        }
        return info | {
            "witness_pixels": pixel(scene, cam, probes),
            "size_px": [scene.render.resolution_x, scene.render.resolution_y],
        }

    def finish(_out: Path, images: list[RenderedCapture]) -> Record:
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
