"""CPU photographs of the real blind pockets, probe poses and steel point rests."""

from itertools import product
from math import atan, cos, hypot, sin, tau
from pathlib import Path

import bmesh
import bpy
from bpy.types import Material, Object, Scene
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

from spatial_benchmark.blender import geometry as g
from spatial_benchmark.blender.objects import area, cube
from spatial_benchmark.dataset.authoring.spec import (
    Capture,
    CaptureSession,
    Record,
    RenderRequest,
    RenderedCapture,
)
from spatial_benchmark.dataset.case import RenderPreset

from .geometry import DATA, layout as world_layout
from .layout import GROUPS, P, ROLES, UNIT, state_for, xyz

XY = tuple[float, float]
Mats = dict[str, Material]
SLATE = "#44554e"
SUPPORT_RADIUS = 0.153
SUPPORT_HEIGHT = 0.54


def matte(name: str, color: P, contrast: float = 0, wood: bool = False) -> Material:
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    p = nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value = (*color, 1)
    p.inputs["Roughness"].default_value = 0.84
    p.inputs["Specular IOR Level"].default_value = 0.15
    if contrast:
        tex = nodes.new("ShaderNodeTexNoise")
        tex.inputs["Scale"].default_value = 9.5
        tex.inputs["Detail"].default_value = 4
        if wood:
            axis = nodes.new("ShaderNodeTexCoord")
            vec = nodes.new("ShaderNodeVectorMath")
            vec.operation = "MULTIPLY"
            vec.inputs[1].default_value = (1.8, 15, 22)
            mat.node_tree.links.new(axis.outputs["Generated"], vec.inputs[0])
            mat.node_tree.links.new(vec.outputs["Vector"], tex.inputs["Vector"])
        ramp = nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].color = (*(c * (1 - contrast) for c in color), 1)
        ramp.color_ramp.elements[1].color = (*(c * (1 + contrast) for c in color), 1)
        mat.node_tree.links.new(tex.outputs["Fac"], ramp.inputs["Fac"])
        mat.node_tree.links.new(ramp.outputs[0], p.inputs["Base Color"])
    return mat


def palette() -> Mats:
    values = {
        "wood": ((0.292, 0.177, 0.076), 0.38, True),
        "bench": ((0.17, 0.145, 0.095), 0.24, True),
        "floor": ((0.17, 0.199, 0.174), 0.23, False),
        "wall": ((0.17, 0.224, 0.203), 0.23, False),
        "joint": ((0.09, 0.12, 0.105), 0.15, False),
        "shade": ((0.024, 0.041, 0.037), 0, False),
        "jade": ((0.021, 0.155, 0.106), 0, False),
        "amber": ((0.31, 0.112, 0.047), 0, False),
        "steel": ((0.58, 0.577, 0.505), 0.06, False),
        "brass": ((0.16, 0.101, 0.039), 0.15, False),
        "plate": ((0.043, 0.085, 0.071), 0.20, False),
        "rim": ((0.25, 0.313, 0.262), 0.10, False),
        "paper": ((0.71, 0.681, 0.523), 0.06, False),
        "peg": ((0.66, 0.14, 0.066), 0, False),
        "marker": ((0.06, 0.09, 0.07), 0, False),
    }
    return {k: matte(k, *v) for k, v in values.items()}


def primary(obj: Object) -> Object:
    obj.visible_diffuse = False
    obj.visible_glossy = False
    obj.visible_transmission = False
    obj.visible_volume_scatter = False
    obj.visible_shadow = False
    return obj


def mesh_graph(
    name: str, points: list[P], facets: list[tuple[int, ...]], m: Material
) -> Object:
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata([xyz(p) for p in points], [], facets)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    mesh.materials.append(m)
    bpy.context.collection.objects.link(obj)
    return primary(obj)


def surface(name: str, points: list[P], m: Material) -> Object:
    return mesh_graph(name, points, [tuple(range(len(points)))], m)


def rect(bounds: list[float]) -> list[XY]:
    a, b, c, d = bounds
    return [(a, c), (b, c), (b, d), (a, d)]


def xy_patch(name: str, bounds: list[float], z: float, m: Material) -> None:
    surface(name, [(*p, z) for p in rect(bounds)], m)


def xz_patch(name: str, bounds: list[float], y: float, m: Material) -> None:
    surface(name, [(x, y, z) for x, z in rect(bounds)], m)


def slab(
    name: str, bounds: list[float], lo: float, hi: float, m: Material, bevel: float = 0
) -> Object:
    a, b, c, d = bounds
    return cube(
        name,
        xyz(((a + b) / 2, (c + d) / 2, (lo + hi) / 2)),
        xyz((b - a, d - c, hi - lo)),
        m,
        UNIT * bevel,
    )


def dot(name: str, x: float, y: float, z: float, r: float, m: Material) -> None:
    surface(
        name,
        [(x + r * cos(tau * i / 32), y + r * sin(tau * i / 32), z) for i in range(32)],
        m,
    )


def text(
    name: str, caption: str, p: P, size: float, m: Material, front: bool = False
) -> None:
    data = bpy.data.curves.new(name, "FONT")
    data.body = caption
    data.size = size * UNIT
    data.align_x = "CENTER"
    data.align_y = "CENTER"
    obj = bpy.data.objects.new(name, data)
    obj.location = xyz(p)
    if front:
        obj.rotation_euler[0] = tau / 4
    data.materials.append(m)
    bpy.context.collection.objects.link(obj)
    primary(obj)


def covers(world: Record) -> dict[str, list[XY]]:
    a, b, c, d = world["jade_outer"]
    e, f, g, h = world["jade_inset"]
    jade = (
        [(f, c), (b, c), (b, d), (a, d), (a, h), (f, h)]
        if e == a
        else [(a, c), (b, c), (b, g), (e, g), (e, d), (a, d)]
    )
    return {"jade": jade, "amber": rect(world["amber_pocket"])}


def inside(box: list[float], x: float, y: float) -> bool:
    a, b, c, d = box
    return a < x < b and c < y < d


def timber(world: Record, m: Material) -> Record:
    width, depth, height = world["body"]
    limits = [world[k] for k in ("jade_outer", "jade_inset", "amber_pocket")]
    x = sorted({0, width, *(p for b in limits for p in b[:2])})
    y = sorted({0, depth, *(p for b in limits for p in b[2:])})
    z = sorted({0, height, height - world["depth_jade"], height - world["depth_amber"]})
    solid = set()
    for i, j, k in product(range(len(x) - 1), range(len(y) - 1), range(len(z) - 1)):
        u, v, w = (x[i] + x[i + 1]) / 2, (y[j] + y[j + 1]) / 2, (z[k] + z[k + 1]) / 2
        jade = inside(world["jade_outer"], u, v) and not inside(
            world["jade_inset"], u, v
        )
        amber = inside(world["amber_pocket"], u, v)
        if (jade and w > height - world["depth_jade"]) or (
            amber and w > height - world["depth_amber"]
        ):
            continue
        solid.add((i, j, k))
    outward = [
        ((-1, 0, 0), (0, 4, 7, 3)),
        ((1, 0, 0), (1, 2, 6, 5)),
        ((0, -1, 0), (0, 1, 5, 4)),
        ((0, 1, 0), (3, 7, 6, 2)),
        ((0, 0, -1), (0, 3, 2, 1)),
        ((0, 0, 1), (4, 5, 6, 7)),
    ]
    points: list[P] = []
    indices = {}
    facets = []
    for i, j, k in sorted(solid):
        a, A, b, B, c, C = x[i], x[i + 1], y[j], y[j + 1], z[k], z[k + 1]
        corners = [
            (a, b, c),
            (A, b, c),
            (A, B, c),
            (a, B, c),
            (a, b, C),
            (A, b, C),
            (A, B, C),
            (a, B, C),
        ]
        for (di, dj, dk), face in outward:
            if (i + di, j + dj, k + dk) in solid:
                continue
            ids = []
            for pos in face:
                pt = corners[pos]
                if pt not in indices:
                    indices[pt] = len(points)
                    points.append(pt)
                ids.append(indices[pt])
            facets.append(tuple(ids))
    body = mesh_graph(
        "Uniform timber body with two actual blind voids", points, facets, m
    )
    audit = bmesh.new()
    audit.from_mesh(body.data)
    good = all(edge.is_manifold for edge in audit.edges)
    volume = audit.calc_volume(signed=True)
    audit.free()
    if not good or volume <= 0:
        raise ValueError(
            "The generated pattern body is not a closed positive-volume solid."
        )
    return {
        "closed": good,
        "volume_m3": volume,
        "bounds_m": [[0, k * UNIT] for k in world["body"]],
        "unique_vertices": len(points),
        "outward_faces": len(facets),
    }


def survey_bar(x: float, y: float, z: float, m: Mats) -> list[P]:
    slab(
        "50 cm mechanic's straightedge",
        [x - 0.17, x + 5.17, y - 0.19, y + 0.19],
        z,
        z + 0.043,
        m["steel"],
        0.026,
    )
    xy_patch(
        "Center line between survey studs",
        [x, x + 5, y - 0.016, y + 0.016],
        z + 0.045,
        m["marker"],
    )
    for u in (x, x + 5):
        dot("Positive red survey datum", u, y, z + 0.047, 0.066, m["peg"])
    text(
        "50 centimeter figure",
        "50 cm",
        (x + 2.5, y - 0.345, z + 0.017),
        0.20,
        m["paper"],
    )
    return [(x, y, z + 0.047), (x + 5, y, z + 0.047)]


def stripe(x: float, y: float, z: float, m: Mats) -> None:
    xy_patch(
        "Dark patterned orientation key",
        [x + 0.13, x + 1.53, y + 0.112, y + 0.555],
        z,
        m["shade"],
    )
    for a in (0.44, 0.92):
        poly = [
            (x + a, y + 0.161, z + 0.001),
            (x + a + 0.102, y + 0.161, z + 0.001),
            (x + a + 0.306, y + 0.501, z + 0.001),
            (x + a + 0.204, y + 0.501, z + 0.001),
        ]
        surface("Pale stripe under the matching corner", poly, m["paper"])


def venue(role: int, m: Mats, dressed: bool) -> None:
    span = (-8, 36, -7, 15) if role > 3 else (-5, 22, -5, 14)
    slab("Pattern shop survey floor", list(span), -0.6, -0.012, m["floor"], 0.015)
    if role in (2, 3):
        slab("Broad timber test bench", [-4, 20, -3, 11], -0.85, 0, m["bench"], 0.032)
        slab(
            "Green inspection room wall", [-6, 24, 13, 13.3], -0.8, 15, m["wall"], 0.015
        )
        for u in (1.85, 9.62, 14.7):
            slab(
                "Bay wall seam", [u - 0.035, u + 0.035, 12.98, 13.01], 0, 13, m["joint"]
            )
        for h in (1.38, 5.72, 6.68, 8.5):
            surface(
                "Green horizontal workshop board seam",
                [
                    (-6, 12.97, h),
                    (24, 12.97, h),
                    (24, 12.97, h + 0.043),
                    (-6, 12.97, h + 0.043),
                ],
                m["joint"],
            )
    else:
        for u in range(-7, 36):
            xy_patch(
                "Thin floor seam", [u - 0.013, u + 0.013, -7, 15], -0.009, m["joint"]
            )
        for v in range(-6, 15):
            xy_patch(
                "Cross joint in shop floor",
                [-7, 36, v - 0.013, v + 0.013],
                -0.008,
                m["joint"],
            )
        if dressed and role == 1:
            for x, y in [(-1.38, 7.36), (12.85, 6.5), (12.96, 7.75)]:
                slab(
                    "Offcut beside but clear of the closed body",
                    [x - 0.18, x + 0.20, y - 0.40, y + 0.46],
                    0,
                    0.24,
                    m["bench"],
                    0.062,
                )
        if dressed and role > 3:
            for x, y in [(-1.31, 1.1), (13.66, 9), (28.69, 0.95)]:
                slab(
                    "Short cleat away from all contact footprints",
                    [x - 0.23, x + 0.29, y - 0.41, y + 0.43],
                    0,
                    0.18,
                    m["bench"],
                    0.043,
                )
    for eye, target, sz, power in [
        ((0.2, -1.5, 3.7), (0.6, 0.25, 0.2), 4.0, 410),
        ((2.4, 1.6, 3.0), (1.2, 0.45, 0.05), 3.8, 335),
    ]:
        lamp = area(eye, sz, power)
        lamp.rotation_euler = (
            (Vector(target) - lamp.location).to_track_quat("-Z", "Y").to_euler()
        )


def adding_lids(world: Record, m: Mats, role: int) -> dict[str, list[XY]]:
    # Above the actual open mouths, a truly opaque seated lid conceals either
    # depth in every retained view. The survey geometry is the closed outline.
    cover = covers(world)
    h = world["body"][2]
    active = {2: "jade", 3: "amber"}.get(role)
    positions = {"jade": (2.12, 5.04), "amber": (9.0, 7.62)}
    for key, shape in cover.items():
        if key != active:
            outline = [shape]
        else:
            u, v = positions[key]
            aperture = [u - 0.28, u + 0.28, v - 0.104, v + 0.104]
            xs = sorted({*(x for x, _ in shape), *aperture[:2]})
            ys = sorted({*(y for _, y in shape), *aperture[2:]})
            case = world["jade_outer"] if key == "jade" else world["amber_pocket"]
            outline = []
            for x, X in zip(xs, xs[1:]):
                for y, Y in zip(ys, ys[1:]):
                    c, d = (x + X) / 2, (y + Y) / 2
                    allowed = inside(case, c, d) and (
                        key != "jade" or not inside(world["jade_inset"], c, d)
                    )
                    if allowed and not inside(aperture, c, d):
                        outline.append(rect([x, X, y, Y]))
        for contour in outline:
            obj = surface(
                "Fitted opaque pocket lid", [(*p, h + 0.006) for p in contour], m[key]
            )
            close = obj.modifiers.new("Physical closure thickness", "SOLIDIFY")
            close.thickness = 0.0018
            close.offset = -1
    for name, (x, y) in {"jade": (2.12, 5.04), "amber": (9.0, 7.62)}.items():
        if role == 1 or role == (3 if name == "jade" else 2):
            dot("Cap of closed gauge socket", x, y, h + 0.010, 0.173, m["brass"])
            dot("Raised nickel screw receiver", x, y, h + 0.016, 0.131, m["steel"])
            cover_slot = [x - 0.084, x + 0.085, y - 0.017, y + 0.017]
            xy_patch("Screw slot", cover_slot, h + 0.017, m["shade"])
    return cover


def gauge(world: Record, role: int, m: Mats) -> Record:
    h = world["body"][2]
    name, x, y = ("jade", 2.12, 5.04) if role == 2 else ("amber", 9.0, 7.62)
    d = world[f"depth_{name}"]
    start = h - d
    stop = start + 6.5
    # The steel foot is a real part of the probe. Its bottom plane coincides
    # with the relevant flat recess floor in each calibrated world.
    primary(
        slab(
            "Probe stem from its floor contact to the cap",
            [x - 0.257, x + 0.257, y - 0.073, y + 0.073],
            start,
            stop,
            m["steel"],
        )
    )
    primary(
        slab(
            "Stem thumb grip",
            [x - 0.395, x + 0.395, y - 0.104, y + 0.104],
            stop - 0.1,
            stop + 0.063,
            m["shade"],
            0.028,
        )
    )
    for u, v in ((-0.88, -0.29), (0.28, 0.86)):
        primary(
            slab(
                "Colored probe shoe",
                [x + u, x + v, y - 0.28, y + 0.28],
                h + 0.009,
                h + 0.48,
                m[name],
                0.056,
            )
        )
    for bounds in (
        [x - 0.96, x + 0.97, y - 0.31, y - 0.106],
        [x - 0.96, x + 0.97, y + 0.106, y + 0.31],
        [x - 0.96, x - 0.282, y - 0.106, y + 0.106],
        [x + 0.282, x + 0.97, y - 0.106, y + 0.106],
    ):
        primary(
            slab(
                "Bearing shoe with clear probe slot",
                bounds,
                h + 0.009,
                h + 0.097,
                m["shade"],
                0.016,
            )
        )
    for i in range(66):
        z = start + i * 0.1
        if z < h - 0.001 or z > stop - 0.071:
            continue
        span = 0.203 if i % 10 == 0 else 0.131 if i % 5 == 0 else 0.075
        xz_patch(
            "Actual sliding probe graduation",
            [x - 0.220, x - 0.220 + span, z - 0.009, z + 0.009],
            y - 0.074,
            m["marker"],
        )
        if i % 10 == 0 and z > h + 0.038:
            text(
                "Centimeter reading on sliding probe",
                str(i),
                (x + 0.132, y - 0.075, z),
                0.178,
                m["marker"],
                True,
            )
    left = [
        (x - 0.921, y - 0.309, h - 0.07),
        (x - 0.246, y - 0.309, h),
        (x - 0.921, y - 0.309, h + 0.075),
    ]
    surface("Physical pale rim arrow", left, m["paper"])
    text(
        "Rim label on fixed gauge foot",
        "RIM",
        (x - 0.691, y - 0.312, h + 0.285),
        0.167,
        m["paper"],
        True,
    )
    text(
        "Probe ruler metric unit",
        "cm",
        (x + 0.606, y - 0.309, h + 0.278),
        0.173,
        m["paper"],
        True,
    )
    column = 0.54 if role == 2 else 11.46
    xz_patch(
        "Fixed dark ruler on block flank",
        [column - 0.235, column + 0.235, 0.006, h - 0.008],
        -0.012,
        m["shade"],
    )
    for i in range(21):
        z = i * 0.2
        p = 0.397 if i % 5 == 0 else 0.157
        xz_patch(
            "Fixed thickness ruler tick",
            [column - 0.217, column - 0.217 + p, z - 0.008, z + 0.008],
            -0.013,
            m["paper"],
        )
        if i % 5 == 0 and i not in (0, 20):
            text(
                "Fixed gauge thickness numeral",
                str(i * 2),
                (column + 0.089, -0.014, z + 0.119),
                0.139,
                m["paper"],
                True,
            )
    text(
        "Fixed body thickness metric unit",
        "cm",
        (column + 0.091, -0.015, 0.275),
        0.137,
        m["paper"],
        True,
    )
    return {
        "part": name,
        "contact_foot": [x, y, start],
        "rim": [x, y, h],
        "pole_tip": [x, y, stop],
        "physical_body_ruler": [[column, -0.014, 0], [column, -0.014, h]],
        "physical_probe_ticks": [
            [x - 0.22, y - 0.074, start + i * 0.1] for i in range(0, 66, 10)
        ],
    }


def stand(world: Record, m: Mats, name: str, offset: float) -> Record:
    X = offset
    slab(
        f"Stand {name} low rectangular platen",
        [X - 0.75, X + 12.70, -0.966, 10.84],
        0.015,
        0.314,
        m["plate"],
        0.058,
    )
    for x in range(13):
        xy_patch(
            "Vertical survey ink on platen",
            [X + x - 0.008, X + x + 0.008, 0, 10],
            0.315,
            m["rim"],
        )
    for y in range(11):
        xy_patch(
            "Horizontal survey ink on platen",
            [X, X + 12, y - 0.008, y + 0.008],
            0.316,
            m["rim"],
        )
    for a, b, c, d in [
        (0, 12, 0, 0.033),
        (0, 12, 9.967, 10),
        (0, 0.033, 0, 10),
        (11.967, 12, 0, 10),
    ]:
        xy_patch(
            "Flush pattern placement perimeter", [X + a, X + b, c, d], 0.317, m["paper"]
        )
    stripe(X, 0, 0.318, m)
    for u, v in [(x, y) for x in (-0.36, 12.37) for y in (-0.5, 5, 10.48)]:
        dot("Sunk platen fastening screw", X + u, v, 0.316, 0.048, m["steel"])
    contacts = []
    for x, y in world["supports"][name]:
        u = x + X
        bpy.ops.mesh.primitive_cylinder_add(
            vertices=48,
            radius=0.215 * UNIT,
            depth=0.052 * UNIT,
            location=xyz((u, y, 0.340)),
        )
        socket = bpy.context.object
        socket.name = "Round bronze rest carrier"
        socket.data.materials.append(m["brass"])
        bpy.ops.mesh.primitive_uv_sphere_add(
            segments=32,
            ring_count=16,
            radius=SUPPORT_RADIUS * UNIT,
            location=xyz((u, y, SUPPORT_HEIGHT - SUPPORT_RADIUS)),
        )
        item = bpy.context.object
        item.name = "Level round steel ball rest"
        item.data.materials.append(m["steel"])
        primary(item)
        for face in item.data.polygons:
            face.use_smooth = True
        contacts.append([u, y, SUPPORT_HEIGHT])
    slab(
        "Dark painted stand badge",
        [X + 10.22, X + 11.72, 8.27, 9.74],
        0.318,
        0.344,
        m["shade"],
        0.046,
    )
    text("Stand key in laid plan", name, (X + 10.96, 9.005, 0.348), 0.69, m["paper"])
    scale = survey_bar(X + 4, -0.55, 0.318, m)
    return {
        "name": name,
        "chart_offset": X,
        "contacts": contacts,
        "scale": scale,
        "board_opposite_corners": [[X, 0, 0.317], [X + 12, 10, 0.317]],
        "contact_radius": SUPPORT_RADIUS,
    }


def tilt_saddle(world: Record, m: Mats) -> Record:
    slope = world["mount_plumb"]
    xz_patch("Powder coated calibration back", [-5.8, 5.8, 0.12, 8.65], 1.2, m["plate"])
    for u in range(-5, 6):
        xz_patch(
            "Fine chart upright", [u - 0.009, u + 0.009, 1.30, 7.60], 1.192, m["rim"]
        )
    for h in range(1, 9):
        xz_patch("Fine chart level", [-5.5, 5.5, h - 0.009, h + 0.009], 1.190, m["rim"])
    for x, z in ((-3.65, 4.40 + slope * -3.65), (3.65, 4.40 + slope * 3.65)):
        slab(
            "Clamped keyed shoe riser",
            [x - 0.23, x + 0.23, -0.06, 0.7],
            0.49,
            z - 0.14,
            m["brass"],
            0.046,
        )
        slab(
            "Lower rail fastener",
            [x - 0.42, x + 0.42, -0.19, 0.77],
            0.49,
            0.74,
            m["steel"],
            0.045,
        )
    rail = cube(
        "Seated common keyed longitudinal stand rail",
        xyz((0, -0.18, 4.4)),
        xyz((hypot(8.44, slope * 8.44), 0.80, 0.40)),
        m["steel"],
        UNIT * 0.040,
    )
    rail.rotation_euler[1] = -atan(slope)

    taps = [(-3.75, -0.61, 4.4 - 3.75 * slope), (3.75, -0.61, 4.4 + 3.75 * slope)]
    for u, y, h in taps:
        surface(
            "Red seated-rail bearing center",
            [
                (u + 0.10 * cos(i * tau / 32), y, h + 0.10 * sin(i * tau / 32))
                for i in range(32)
            ],
            m["peg"],
        )

    def key_patch(name: str, face: list[XY], y: float, material: Material) -> None:
        surface(name, [(x, y, 4.4 + x * slope + z) for x, z in face], material)

    key_patch(
        "Fixed striped shoe at the reference end",
        rect([-3.54, -2.67, -0.152, 0.152]),
        -0.614,
        m["shade"],
    )
    for a in (-3.38, -3.10):
        key_patch(
            "Pale slash on the matching striped end",
            [(a, -0.115), (a + 0.082, -0.115), (a + 0.218, 0.115), (a + 0.138, 0.115)],
            -0.617,
            m["paper"],
        )
    plumb = [[5.02, -0.96, 7.17], [5.02, -0.96, 1.63]]
    u, y, _ = plumb[0]
    xz_patch(
        "Free hanging plumb wire", [u - 0.028, u + 0.028, 1.64, 7.17], y, m["paper"]
    )
    surface(
        "Brass freely hanging plumb bob",
        [
            (u - 0.18, y, 1.86),
            (u + 0.18, y, 1.86),
            (u + 0.125, y, 1.61),
            (u, y, 1.37),
            (u - 0.125, y, 1.61),
        ],
        m["brass"],
    )
    text("Head label", "FITTED STAND MOUNT", (0, 1.16, 8.05), 0.37, m["paper"], True)
    text("Plumb label", "FREE PLUMB", (4.81, 1.16, 7.80), 0.24, m["paper"], True)
    return {
        "axis_taps": [list(p) for p in taps],
        "plumb_wire": plumb,
        "plumb_ratio": slope,
    }


def session(
    original: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    items = {}
    if original != DATA:
        raise ValueError(
            "The render config must carry the complete validated part layout."
        )

    def prepare(capture: Capture) -> Scene:
        role, state = state_for(capture.variant, capture.view.id)
        frame = ROLES[role]
        y = world_layout(state)
        scene = g.scene()
        scale = 0.63 if request.stage == "prototype" else 1
        width, height = frame.native
        g.configure_render(
            scene,
            round(width * scale),
            round(height * scale),
            preset.threads,
            preset.samples,
        )
        scene.cycles.max_bounces = 3
        scene.view_settings.look = "AgX - Medium High Contrast"
        scene.view_settings.exposure = -0.43
        scene.world.use_nodes = True
        sky = scene.world.node_tree.nodes.get("Background")
        sky.inputs["Color"].default_value = (0.45, 0.41, 0.34, 1)
        sky.inputs["Strength"].default_value = 0.57
        mat = palette()
        venue(role, mat, request.extra_clutter or preset.background_clutter)
        if role <= 3:
            solid = timber(y, mat["wood"])
            top = adding_lids(y, mat, role)
            shape = {
                "solid": solid,
                "covers": top,
                "depths": [y["depth_jade"], y["depth_amber"]],
            }
            if role == 1:
                shape["scale"] = survey_bar(4.25, -0.79, -0.003, mat)
                stripe(0, 0, y["body"][2] + 0.010, mat)
            else:
                shape["gauge"] = gauge(y, role, mat)
        elif role == 6:
            shape = tilt_saddle(y, mat)
        else:
            shape = {
                "stands": [
                    stand(y, mat, k, i * 877 / 57) for i, k in enumerate(GROUPS[role])
                ]
            }
        c = g.perspective(capture.view.eye, capture.view.look_at, capture.view.lens_mm)
        c.name = capture.view.name
        if role in (1, 4, 5):
            c.rotation_euler = (0, 0, 0)
        c.data.type = "ORTHO"
        c.data.sensor_fit = "HORIZONTAL"
        c.data.ortho_scale = frame.span * UNIT
        items[(capture.variant, capture.view.id)] = {
            "role": role,
            "state": state,
            "parts": shape,
        }
        return scene

    def inspect(scene: Scene, c: Object, capture: Capture) -> Record:
        this = items[(capture.variant, capture.view.id)]
        parts = this["parts"]
        w, h = scene.render.resolution_x, scene.render.resolution_y
        bpy.context.view_layer.update()

        def pix(p: P) -> list[float]:
            q = world_to_camera_view(scene, c, Vector(xyz(p)))
            return [round(q.x * w, 6), round((1 - q.y) * h, 6)]

        role = this["role"]
        if role == 1:
            H = DATA["body"][2]
            pixels = {
                "scale": list(map(pix, parts["scale"])),
                "body": [pix((0, 0, H)), pix((12, 10, H))],
                "covers": {
                    k: [pix((*xy, H)) for xy in pts]
                    for k, pts in parts["covers"].items()
                },
            }
        elif role <= 3:
            gauge_data = parts["gauge"]
            pixels = {
                k: pix(gauge_data[k]) for k in ("contact_foot", "rim", "pole_tip")
            }
            pixels |= {
                k: list(map(pix, gauge_data[k]))
                for k in ("physical_body_ruler", "physical_probe_ticks")
            }
        elif role == 6:
            pixels = {k: list(map(pix, parts[k])) for k in ("axis_taps", "plumb_wire")}
        else:
            pixels = {
                row["name"]: {
                    k: list(map(pix, row[k]))
                    for k in ("contacts", "scale", "board_opposite_corners")
                }
                for row in parts["stands"]
            }
        return this | {
            "pixels": pixels,
            "native_size": [w, h],
            "device": scene.cycles.device,
            "camera_type": c.data.type,
        }

    def finish(_root: Path, rows: list[RenderedCapture]) -> Record:
        return {
            "authored_layout": original,
            "stage": request.stage,
            "captures": [
                {
                    "variant": row.capture.variant,
                    "view": row.capture.view.id,
                    "path": row.capture.relative_path.as_posix(),
                    "sha256": row.sha256,
                    "findings": row.findings,
                }
                for row in rows
            ],
        }

    return CaptureSession(prepare, inspect, finish_pool=finish)
