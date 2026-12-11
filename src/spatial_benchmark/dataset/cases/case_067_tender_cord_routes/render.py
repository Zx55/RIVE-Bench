"""CPU Cycles photographs of continuous finite ropes, capped posts and removable surveys."""

from itertools import pairwise
from math import ceil, cos, hypot, pi, sin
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

from .geometry import Point, active_parts, bow, mouth_points, order
from .layout import role_state

P3 = tuple[float, float, float]
Box = tuple[float, float, float, float]
Mats = dict[str, Material]
PORT_COLORS = ("amber", "mint", "ochre", "violet", "lime", "blue", "lilac", "sand")
RETURN_COLORS = ("terracotta", "petrol", "orchid", "honey", "leaf")
STROKES = {
    "amber": (0.68, 0.45, 0.14),
    "mint": (0.22, 0.55, 0.47),
    "ochre": (0.63, 0.25, 0.17),
    "violet": (0.34, 0.22, 0.61),
    "lime": (0.43, 0.52, 0.19),
    "blue": (0.18, 0.38, 0.66),
    "lilac": (0.54, 0.34, 0.62),
    "sand": (0.64, 0.45, 0.26),
    "terracotta": (0.58, 0.174, 0.097),
    "petrol": (0.040, 0.55, 0.52),
    "orchid": (0.48, 0.29, 0.66),
    "honey": (0.72, 0.52, 0.105),
    "leaf": (0.44, 0.66, 0.105),
    "braid": (0.84, 0.62, 0.34),
    "light": (0.91, 0.84, 0.59),
    "ink": (0.021, 0.039, 0.034),
    "sheet": (0.086, 0.122, 0.108),
    "mat": (0.139, 0.207, 0.183),
    "rail": (0.104, 0.169, 0.126),
    "metal": (0.43, 0.49, 0.42),
    "brass": (0.55, 0.41, 0.19),
    "felt": (0.17, 0.21, 0.174),
    "wood0": (0.28, 0.185, 0.108),
    "wood1": (0.246, 0.144, 0.090),
    "wood2": (0.31, 0.207, 0.130),
    "rubber": (0.092, 0.12, 0.09),
}


def materials() -> Mats:
    result = {}
    for k, c in STROKES.items():
        mat = bpy.data.materials.new(k)
        mat.use_nodes = True
        tree = mat.node_tree
        shader = tree.nodes["Principled BSDF"]
        shader.inputs["Base Color"].default_value = (*c, 1)
        shader.inputs["Roughness"].default_value = 0.70
        if k in ("metal", "brass"):
            shader.inputs["Metallic"].default_value = 0.30
            shader.inputs["Roughness"].default_value = 0.46
        wood = k.startswith("wood")
        if wood or k in ("braid", "mat", "sheet"):
            tex = tree.nodes.new("ShaderNodeTexCoord")
            direction = tree.nodes.new("ShaderNodeVectorMath")
            direction.operation = "MULTIPLY"
            direction.inputs[1].default_value = (
                (18, 0.26, 1.2) if wood else (1, 1, 0) if k == "braid" else (1, 1, 1)
            )
            rng = tree.nodes.new("ShaderNodeTexNoise")
            rng.inputs["Scale"].default_value = (
                30 if wood else 162 if k == "braid" else 80
            )
            ramp = tree.nodes.new("ShaderNodeValToRGB")
            for i, f in enumerate((0.72, 1.08) if wood else (0.89, 1.03)):
                ramp.color_ramp.elements[i].color = (*(f * x for x in c), 1)
            tree.links.new(tex.outputs["Object"], direction.inputs[0])
            tree.links.new(direction.outputs["Vector"], rng.inputs["Vector"])
            tree.links.new(rng.outputs["Fac"], ramp.inputs[0])
            tree.links.new(ramp.outputs["Color"], shader.inputs["Base Color"])
        result[k] = mat
    return result


def tile(
    name: str, b: Box, z: float, h: float, material: Material, bevel: float = 0
) -> Object:
    x, y, u, v = b
    return cube(
        name, ((x + u) / 2, (y + v) / 2, z - h / 2), (u - x, v - y, h), material, bevel
    )


def legend(words: str, at: P3, size: float, color: Material) -> None:
    data = bpy.data.curves.new(words, "FONT")
    data.body, data.size = words, size
    data.align_x = data.align_y = "CENTER"
    item = bpy.data.objects.new(words, data)
    item.location = at
    bpy.context.collection.objects.link(item)
    data.materials.append(color)


def rivet(x: float, y: float, z: float, m: Mats) -> None:
    cylinder("Steel bench fastener", (x, y, z), 0.0043, 0.0021, m["metal"])
    slot = tile(
        "Inset slot",
        (x - 0.003, y - 0.0005, x + 0.003, y + 0.0005),
        z + 0.00105,
        0.00012,
        m["rail"],
    )
    slot.rotation_euler.z = 0.50


def rod(name: str, points: list[P3], mat: Material, radius: float) -> Object:
    data = bpy.data.curves.new(name, "CURVE")
    data.dimensions = "3D"
    data.bevel_depth = radius
    data.bevel_resolution = 3
    data.use_fill_caps = True
    spl = data.splines.new("POLY")
    spl.points.add(len(points) - 1)
    for p, q in zip(spl.points, points, strict=True):
        p.co = (*q, 1)
    obj = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(obj)
    data.materials.append(mat)
    return obj


def subdivide(path: list[Point], step: float = 3.5) -> list[Point]:
    result = [path[0]]
    for (a, b), (x, y) in pairwise(path):
        count = max(1, ceil(hypot(x - a, y - b) / step))
        result.extend(
            (a + (x - a) * t / count, b + (y - b) * t / count)
            for t in range(1, count + 1)
        )
    return result


def path_geometry(node: Record, letter: str, offset: float, m: Mats) -> Record:
    stages = active_parts(node, letter)
    links = sorted(order(node, letter), key=lambda r: (min(r), max(r)))
    # The visible return jackets do not encode the traversal order.
    permutation = (2, 0, 4, 1, 3) if letter in ("A", "D") else (3, 4, 2, 0, 1)
    keys = mouth_points(node)
    guide = node["guide_endpoints_mm"]
    keys[0], keys[9] = (tuple(a[:2]) for a in guide)
    lo, hi = (a[2] for a in guide)
    y0 = node["mouth_y_mm"]
    rise = (hi - lo) / len(stages)
    archive = []
    xyz = []
    used = []
    for i, stage in enumerate(stages):
        dense = subdivide(stage["path"])
        lengths = [0.0]
        for (a, b), (c, d) in pairwise(dense):
            lengths.append(lengths[-1] + hypot(a - c, b - d))
        ends = stage.get("conn")
        metric = []
        for (a, b), travel in zip(dense, lengths, strict=True):
            phase_height = lo + rise * (i + travel / lengths[-1])
            ramp = min(1.0, max(0.0, (y0 - b) / 24.0)) if ends is not None else 0.0
            z = 105.0 + ramp * (phase_height - 105.0)
            metric.append((a * 0.001, b * 0.001 + offset, z * 0.001))
        label = (
            "braid"
            if ends is None
            else RETURN_COLORS[permutation[links.index(tuple(ends))]]
        )
        start = 0 if i == 0 else 1
        xyz.extend(metric[start:])
        used.extend([label] * len(metric[start:]))
        info = {k: v for k, v in stage.items() if k != "path"}
        info.update(
            {
                "bounds_z_mm": [
                    min(p[2] * 1000 for p in metric),
                    max(p[2] * 1000 for p in metric),
                ],
                "ordered_crossings_z_band_mm": [lo + rise * i, lo + rise * (i + 1)],
                "end_xyz": [metric[0], metric[-1]],
                "material": label,
            }
        )
        if ends is None:
            info["cross_north"] = node["bypasses"].get(letter) != stage["arch"]
        else:
            # Crop witnesses lie on the connected straight lead, beyond any sleeve.
            def readout(port: int) -> P3:
                x, y = keys[port]
                where = y + 14 if port in (0, 9) else y0 - 26
                return x * 0.001, where * 0.001 + offset, 0

            info["leads_xyz"] = [readout(t) for t in ends]
        archive.append(info)

    # A single joined tube with local persistent material transitions.
    verts = []
    faces = []
    face_colors = []
    rings = 14
    thickness = node["cord_radius_mm"] * 0.001
    for j, p in enumerate(xyz):
        v = Vector(p)
        tangent = Vector(xyz[min(j + 1, len(xyz) - 1)]) - Vector(xyz[max(0, j - 1)])
        tangent.normalize()
        flank = Vector((-tangent.y, tangent.x, 0)).normalized()
        up = tangent.cross(flank)
        for k in range(rings):
            a = 2 * pi * k / rings
            verts.append(tuple(v + thickness * (cos(a) * flank + sin(a) * up)))
        if not j:
            continue
        for k in range(rings):
            neighbor = (k + 1) % rings
            i = (j - 1) * rings
            faces.append((i + k, i + neighbor, i + rings + neighbor, i + rings + k))
            face_colors.append(used[j])
    faces.extend(
        [tuple(reversed(range(rings))), tuple(range(len(verts) - rings, len(verts)))]
    )
    face_colors.extend([used[0], used[-1]])
    mesh = bpy.data.meshes.new("Handed finite cord mesh")
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    item = bpy.data.objects.new("Continuous braided cord", mesh)
    bpy.context.collection.objects.link(item)
    names = ("braid", *RETURN_COLORS)
    for name in names:
        item.data.materials.append(m[name])
    for face, label in zip(mesh.polygons, face_colors, strict=True):
        face.material_index = names.index(label)
        face.use_smooth = True

    # Strictly no overlap between separate outer bows in top projection.
    expected_bows = {}
    for branch in node["ports"]:
        is_left = branch[0] == "L"
        cx, cy = node["post_centers_mm"]["left" if is_left else "right"]
        rad = node["loop_radii_mm"]["inner" if branch[1] == "I" else "outer"]
        shape = bow(node, branch, False)
        probe = (
            (cx * 0.001, (cy + rad) * 0.001 + offset, 0),
            (cx * 0.001, (cy - 18) * 0.001 + offset, 0),
        )
        expected_bows[branch] = {
            "arc_probe_xyz": probe[0],
            "inside_reference_xyz": probe[1],
            "first_mouth": node["ports"][branch][0],
            "other_mouth": node["ports"][branch][1],
            "has_turn": node["bypasses"].get(letter) != branch,
            "z_limits_mm": [
                min(s["bounds_z_mm"][0] for s in archive if s.get("arch") == branch),
                max(s["bounds_z_mm"][1] for s in archive if s.get("arch") == branch),
            ],
            "outline_extent_mm": [max(y for _, y in shape), min(y for _, y in shape)],
        }
    return {
        "bow_reads": expected_bows,
        "stages": archive,
        "raw_extents_mm": [lo, hi],
        "continuous_tube_vertices": len(verts),
        "seam_transition": {
            "bow_height_mm": 105.0,
            "ramp_strip_mm": [y0 - 24, y0],
            "all_ramps_parallel": True,
        },
    }


def guide_hardware(x: float, y: float, z: float, right: bool, m: Mats) -> None:
    n = 64
    cross = 11
    side = 1 if right else -1
    diagonal = 2**-0.5
    verts = []
    for i in range(n):
        a = 2 * pi * i / n
        for j in range(cross):
            b = 2 * pi * j / cross
            r = 0.0126 + 0.0019 * cos(b)
            rim = r * cos(a)
            thickness = 0.0019 * sin(b)
            verts.append(
                (
                    x + diagonal * (rim + side * thickness),
                    y + diagonal * (side * rim - thickness),
                    z + r * sin(a),
                )
            )
    faces = []
    for i in range(n):
        for j in range(cross):
            u, v = (i + 1) % n, (j + 1) % cross
            faces.append((i * cross + j, u * cross + j, u * cross + v, i * cross + v))
    mesh = bpy.data.meshes.new("Actual circular guide eye")
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    item = bpy.data.objects.new("Fixed brass cord guide", mesh)
    bpy.context.collection.objects.link(item)
    item.data.materials.append(m["brass"])
    a, b = sorted((x + side * 0.0083, side * 0.338))
    tile(
        "Guide bracket from outside movable tray",
        (a, y + 0.005, b, y + 0.0135),
        z + 0.0042,
        0.0084,
        m["metal"],
        0.001,
    )
    anchor = side * 0.333
    tile(
        "External guide mount",
        (anchor - 0.008, y - 0.011, anchor + 0.008, y + 0.011),
        z,
        0.010 + z,
        m["rail"],
        0.002,
    )
    # A permanent engraved position marker remains visible under the guide.
    cylinder(
        "Engraved guide position roundel", (x, y, 0.00048), 0.011, 0.00085, m["brass"]
    )
    cylinder(
        "Matte dark center of guide position roundel",
        (x, y, 0.00099),
        0.0054,
        0.00022,
        m["mat"],
    )


def tray(offset: float, letter: str, node: Record, role: int, m: Mats) -> Record:
    def r(a: float, b: float, c: float, d: float) -> Box:
        return (a, b + offset, c, d + offset)

    post = role in (1, 2)
    tile(
        "Whole oak-backed work tray",
        r(-0.322, -0.281, 0.322, 0.271),
        -0.003,
        0.029,
        m["rail"],
        0.006,
    )
    tile(
        "Flat green tray deck",
        r(-0.312, -0.270, 0.312, 0.260),
        0,
        0.014,
        m["mat"],
        0.0012,
    )
    for a, b in ((-0.322, -0.312), (0.312, 0.322)):
        tile(
            "Perimeter tray edge",
            r(a, -0.280, b, 0.271),
            0.009,
            0.020,
            m["rail"],
            0.002,
        )
    for a, b in ((-0.281, -0.270), (0.260, 0.271)):
        tile(
            "Perimeter tray lip", r(-0.322, a, 0.322, b), 0.009, 0.020, m["rail"], 0.002
        )
    body = path_geometry(node, letter, offset, m)
    caps = []
    for x, y in node["post_centers_mm"].values():
        a, b = x * 0.001, y * 0.001 + offset
        underside = node["cap_bottom_mm"] * 0.001
        cylinder(
            "Immovable post shaft",
            (a, b, underside / 2),
            node["post_radius_mm"] * 0.001,
            underside,
            m["brass"],
        )
        cylinder(
            "Large flared post cap",
            (a, b, underside + 0.0039),
            node["cap_radius_mm"] * 0.001,
            0.0078,
            m["metal"],
        )
        cylinder(
            "Circular cap detail", (a, b, underside + 0.0085), 0.016, 0.0012, m["brass"]
        )
        rivet(a, b, underside + 0.0092, m)
        caps.append((a, b, underside + 0.009))
    for j, (gx, gy, gz) in enumerate(node["guide_endpoints_mm"]):
        guide_hardware(gx * 0.001, gy * 0.001 + offset, gz * 0.001, bool(j), m)
    y = offset - 0.223
    for i in range(-249, 245, 20):
        tile(
            "Plain paint dash for straight guide-to-guide run",
            (i * 0.001, y - 0.0015, (i + 13) * 0.001, y + 0.0015),
            0.00026,
            0.00015,
            m["light"],
        )
    legend("GUIDE", (-0.217, y - 0.016, 0.0006), 0.0146, m["light"])
    legend("REEL GUIDE", (0.218, y - 0.016, 0.0006), 0.0146, m["light"])
    reel_y = y + 0.003
    cylinder(
        "Take-up reel end flange", (0.303, reel_y, 0.210), 0.013, 0.006, m["brass"]
    )
    cylinder(
        "Take-up reel central hub", (0.303, reel_y, 0.214), 0.0082, 0.006, m["rail"]
    )
    rod(
        "Outer inactive reel tail",
        [(0.266, y, 0.214), (0.278, y - 0.007, 0.214), (0.291, reel_y - 0.006, 0.214)],
        m["braid"],
        0.00245,
    )

    mouth = node["mouth_y_mm"] * 0.001
    masked_edge = mouth + (0.009 if post else -0.009)
    hood = (-0.271, masked_edge) if post else (masked_edge, 0.260)
    cover_top = 0.254 if post else 0.269
    y0, y1 = hood
    tile(
        "Removable opaque survey cover",
        r(-0.313, y0, 0.313, y1),
        cover_top,
        0.013,
        m["sheet"],
        0,
    )
    mid = (y0 + y1) / 2
    for xx in (-0.030, 0.030):
        tile(
            "Detachable cover handle anchor",
            r(xx - 0.008, mid - 0.006, xx + 0.008, mid + 0.006),
            cover_top + 0.009,
            0.009,
            m["rail"],
            0.002,
        )
    tile(
        "Physical raised carry grip on the cover",
        r(-0.033, mid - 0.005, 0.033, mid + 0.005),
        cover_top + 0.014,
        0.007,
        m["metal"],
        0.0025,
    )
    for x in (-0.315, 0.315):
        tile(
            "Temporary side support of the survey cover",
            r(x - 0.006, y0 + 0.01, x + 0.006, y1 - 0.01),
            cover_top - 0.013,
            cover_top - 0.01,
            m["rail"],
            0.0010,
        )
        for y_at in (y0 + 0.03, y1 - 0.022):
            rivet(x, y_at + offset, cover_top + 0.001, m)

    tag = {}
    for slot, (x, y) in mouth_points(node).items():
        a = x * 0.001
        b = y * 0.001
        label_y = masked_edge + (-1 if post else 1) * (0.015 if slot % 2 else 0.028)
        selected = PORT_COLORS[slot - 1]
        tile(
            "Raised stamped register tag",
            r(a - 0.0092, label_y - 0.009, a + 0.0092, label_y + 0.009),
            cover_top + 0.0013,
            0.0013,
            m[selected],
            0.00065,
        )
        legend(str(slot), (a, label_y + offset, cover_top + 0.0015), 0.0175, m["ink"])
        # The match mark goes up to the physical edge of the same port.
        y_low, y_high = sorted((label_y, masked_edge))
        tile(
            "Short keyed seam alignment line",
            r(a - 0.0009, y_low, a + 0.0009, y_high),
            cover_top + 0.00066,
            0.00022,
            m[selected],
        )
        tag[str(slot)] = {
            "mouth_xyz": (a, b + offset, 0),
            "tag_xyz": (a, label_y + offset, cover_top + 0.0015),
            "material": selected,
        }
    lab_y = mouth - 0.041 if post else mouth + 0.043
    tile(
        "Brass survey tray ID",
        r(-0.295, lab_y - 0.012, -0.262, lab_y + 0.012),
        cover_top + 0.0018,
        0.0016,
        m["brass"],
        0.001,
    )
    legend(letter, (-0.279, offset + lab_y, cover_top + 0.0020), 0.0205, m["ink"])
    return body | {
        "posts_xyz": caps,
        "tags": tag,
        "cover_top_m": cover_top,
        "plan_guides_xyz": [
            (x * 0.001, y * 0.001 + offset, z * 0.001)
            for x, y, z in node["guide_endpoints_mm"]
        ],
        "floor_line_xyz": [
            (-0.22, offset - 0.223, 0.00026),
            (0.22, offset - 0.223, 0.00026),
        ],
        "cover_role": "returns" if post else "bows",
        "guide_setup": {
            "mid_torus_radius_mm": 12.6,
            "metal_radius_mm": 1.9,
            "bore_angle_deg": 45,
        },
        "cover_probe_xyz": (-0.07, offset + sum(hood) / 2, cover_top),
    }


def background(m: Mats, extra: bool) -> None:
    for i in range(-13, 14):
        x = i * 0.103
        p = tile(
            "Workshop workbench plank",
            (x - 0.0508, -1.14, x + 0.0508, 1.10),
            -0.034,
            0.074,
            m[f"wood{i % 3}"],
            0.00125,
        )
        p.rotation_euler.z = 0.013
    if extra:
        tile(
            "Spare setter folded rubber pad",
            (-0.424, 0.020, -0.366, 0.140),
            -0.014,
            0.017,
            m["felt"],
            0.004,
        )
        bit = tile(
            "Disused slim brass marking tool",
            (0.382, -0.082, 0.403, 0.062),
            -0.016,
            0.009,
            m["brass"],
            0.004,
        )
        bit.rotation_euler.z = 0.25


def lamps(scene: Scene) -> None:
    sun = bpy.data.lights.new("Axial diffuse record lamp", "SUN")
    sun.energy = 2.36
    sun.angle = 0
    p = bpy.data.objects.new(sun.name, sun)
    bpy.context.collection.objects.link(p)
    scene.world.color = (0.065, 0.065, 0.065)
    scene.cycles.diffuse_bounces = 0
    scene.cycles.glossy_bounces = 0


def project(
    scene: Scene, cam: Object, key: str, value: Record | list | tuple
) -> Record | list:
    if isinstance(value, dict):
        return {
            k: project(scene, cam, k, v) if isinstance(v, (dict, list, tuple)) else v
            for k, v in value.items()
        }
    if (
        key.endswith("_xyz")
        and len(value) == 3
        and all(type(v) in (int, float) for v in value)
    ):
        item = world_to_camera_view(scene, cam, Vector(value))
        return [
            round(item.x * scene.render.resolution_x, 6),
            round((1 - item.y) * scene.render.resolution_y, 6),
        ]
    return [
        project(scene, cam, key, v) if isinstance(v, (dict, list, tuple)) else v
        for v in value
    ]


def inspect_ray(scene: Scene, source: P3) -> Record:
    graph = bpy.context.evaluated_depsgraph_get()
    point = Vector((source[0], source[1], 1.1))
    hit, where, _, _, ob, _ = scene.ray_cast(graph, point, Vector((0, 0, -1)))
    return {
        "hit": hit,
        "entity": ob.name if hit else None,
        "z": round(where.z, 6) if hit else None,
    }


def session(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    evidence = {}

    def prepare(capture: Capture) -> Scene:
        role, state = role_state(capture.variant, capture.view.id)
        node = layout["worlds"][state]
        sc = g.scene()
        g.configure_render(
            sc, preset.width, preset.height, preset.threads, preset.samples
        )
        sc.render.image_settings.color_mode = "RGB"
        m = materials()
        lamps(sc)
        background(m, request.extra_clutter or preset.background_clutter)
        group = "AC" if role % 2 else "BD"
        stored = {
            key: tray(offset, key, node, role, m)
            for key, offset in zip(group, (0.289, -0.289), strict=True)
        }
        camera = g.perspective((0, -0.006, 1.3), (0, -0.006, 0), 52)
        camera.data.type = "ORTHO"
        camera.data.sensor_fit = "HORIZONTAL"
        camera.data.ortho_scale = 0.903
        camera.name = capture.view.name
        evidence[capture.variant, capture.view.id] = {
            "role": role,
            "world": state,
            "trays": stored,
            "engine": sc.render.engine,
            "device": sc.cycles.device,
            "size_px": [preset.width, preset.height],
            "ortho_scale": camera.data.ortho_scale,
        }
        return sc

    def inspect(sc: Scene, cam: Object, capture: Capture) -> Record:
        data = evidence[capture.variant, capture.view.id]
        hits = {}
        for k, t in data["trays"].items():
            variants = {}
            for b, p in t["bow_reads"].items():
                variants[b] = inspect_ray(sc, p["arc_probe_xyz"])
            hits[k] = {
                "occluding_cover": inspect_ray(sc, t["cover_probe_xyz"]),
                "bows": variants,
            }
        return data | {
            "witness_pixels": project(sc, cam, "", data["trays"]),
            "ray_hits": hits,
        }

    def finish(_root: Path, items: list[RenderedCapture]) -> Record:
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
