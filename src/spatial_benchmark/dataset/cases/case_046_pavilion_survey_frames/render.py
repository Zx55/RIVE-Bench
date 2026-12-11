"""CPU pavilion render with removable opaque boots and surveyed ball centers."""

from itertools import combinations
from math import cos, pi, sin
from pathlib import Path

import bpy
from bpy.types import Material, Object, Scene
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

from spatial_benchmark.blender import geometry as g
from spatial_benchmark.blender.objects import area, cube, cylinder
from spatial_benchmark.dataset.authoring.spec import (
    Capture,
    CaptureSession,
    Record,
    RenderRequest,
    RenderedCapture,
)
from spatial_benchmark.dataset.case import RenderPreset

from .geometry import DATA, P, REF_STATIONS, frame, locating_edge, upper_socket
from .layout import CAMERAS, UNIT, state_for, xyz

Mats = dict[str, Material]
BALL = 0.172
BOOT_LENGTH = 0.245
BOOT_INNER = 0.205
BOOT_OUTER = 0.236
REF_HEIGHT = 2.13
BASE_HEIGHT = 0.72


def material(
    name: str, rgb: P, rough: float, metal: float, contrast: float = 0
) -> Material:
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    tree = m.node_tree
    bsdf = tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*rgb, 1)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    bsdf.inputs["Specular IOR Level"].default_value = 0.23
    if contrast:
        noise = tree.nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = 5.2
        noise.inputs["Detail"].default_value = 3.1
        ramp = tree.nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].color = (*(v * (1 - contrast) for v in rgb), 1)
        ramp.color_ramp.elements[1].color = (*(v * (1 + contrast) for v in rgb), 1)
        tree.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
        tree.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    return m


def palette() -> Mats:
    rows = {
        "coral": ((0.66, 0.041, 0.017), 0.61, 0),
        "blue": ((0.016, 0.108, 0.62), 0.60, 0),
        "green": ((0.101, 0.50, 0.024), 0.59, 0),
        "ivory": ((0.74, 0.66, 0.49), 0.65, 0),
        "gold": ((0.77, 0.355, 0.029), 0.51, 0.17),
        "silver": ((0.65, 0.67, 0.65), 0.57, 0.13),
        "steel": ((0.038, 0.066, 0.060), 0.62, 0.18),
        "dark": ((0.019, 0.027, 0.028), 0.84, 0),
        "boot": ((0.036, 0.049, 0.047), 0.87, 0),
        "boot_face": ((0.54, 0.61, 0.58), 0.76, 0),
        "cup": ((0.20, 0.164, 0.11), 0.70, 0.15),
        "plate": ((0.057, 0.094, 0.072), 0.71, 0.18),
        "ink": ((0.84, 0.74, 0.49), 0.65, 0),
        "wood": ((0.27, 0.138, 0.066), 0.76, 0),
        "wood_edge": ((0.176, 0.087, 0.041), 0.82, 0),
        "stone": ((0.29, 0.281, 0.231), 0.86, 0),
        "paver": ((0.25, 0.221, 0.169), 0.92, 0),
        "paver_alt": ((0.296, 0.273, 0.219), 0.90, 0),
        "mortar": ((0.135, 0.125, 0.105), 0.96, 0),
        "wall": ((0.32, 0.31, 0.261), 0.88, 0),
        "canvas": ((0.252, 0.217, 0.159), 0.90, 0),
    }
    textures = {
        "wood": 0.33,
        "wood_edge": 0.29,
        "stone": 0.31,
        "paver": 0.24,
        "paver_alt": 0.21,
        "wall": 0.25,
        "canvas": 0.25,
    }
    return {
        name: material(name, *values, textures.get(name, 0.0))
        for name, values in rows.items()
    }


def slab(name: str, p: P, size: P, m: Material, bevel: float = 0.017) -> Object:
    return cube(name, xyz(p), xyz(size), m, bevel * UNIT)


def rod(name: str, a: P | Vector, b: P | Vector, r: float, m: Material) -> Object:
    A, B = Vector(xyz(tuple(a))), Vector(xyz(tuple(b)))
    obj = cylinder(name, tuple((A + B) / 2), r * UNIT, (B - A).length, m)
    obj.rotation_euler = (B - A).to_track_quat("Z", "Y").to_euler()
    for poly in obj.data.polygons:
        poly.use_smooth = poly.loop_total == 4
    return obj


def ball(name: str, p: P | Vector, m: Material) -> None:
    bpy.ops.mesh.primitive_uv_sphere_add(
        segments=32, ring_count=20, radius=BALL * UNIT, location=xyz(tuple(p))
    )
    obj = bpy.context.object
    obj.name = name
    obj.data.materials.append(m)
    obj.visible_diffuse = False
    obj.visible_glossy = False
    obj.visible_transmission = False
    obj.visible_volume_scatter = False
    for poly in obj.data.polygons:
        poly.use_smooth = True


def ring_sleeve(
    name: str,
    center: Vector,
    axis: Vector,
    near: float,
    far: float,
    inner: float,
    outer: float,
    mat: Material,
) -> None:
    top = Vector((0, 0, 1)) if abs(axis.z) < 0.9 else Vector((0, 1, 0))
    across = axis.cross(top)
    n = 48
    points = []
    for z, r in ((near, outer), (far, outer), (far, inner), (near, inner)):
        for i in range(n):
            a = 2 * pi * i / n
            points.append(
                xyz(tuple(center + axis * z + r * (cos(a) * top + sin(a) * across)))
            )
    faces = []
    for j in range(4):
        k = (j + 1) % 4
        faces.extend(
            (j * n + i, j * n + (i + 1) % n, k * n + (i + 1) % n, k * n + i)
            for i in range(n)
        )
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(points, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    obj.data.materials.append(mat)
    bpy.context.collection.objects.link(obj)
    for i, poly in enumerate(mesh.polygons):
        poly.use_smooth = (i // n) % 2 == 0


def boot(center: Vector, outward: Vector, m: Mats) -> None:
    ring_sleeve(
        "Hollow opaque rubber boot",
        center,
        outward,
        -BOOT_LENGTH,
        BOOT_LENGTH,
        BOOT_INNER,
        BOOT_OUTER,
        m["boot"],
    )
    rod(
        "Pale closed outer boot face",
        center + outward * (BOOT_LENGTH - 0.023),
        center + outward * (BOOT_LENGTH + 0.026),
        BOOT_INNER,
        m["boot_face"],
    )
    ring_sleeve(
        "Dark inboard fitted shaft gasket",
        center,
        outward,
        -BOOT_LENGTH - 0.023,
        -BOOT_LENGTH + 0.022,
        0.0558,
        BOOT_INNER,
        m["dark"],
    )


def label(text: str, at: P, mats: Mats) -> None:
    data = bpy.data.curves.new(f"Engraved {text}", "FONT")
    data.body = text
    data.size = 0.227 * UNIT
    data.align_x = "CENTER"
    data.align_y = "CENTER"
    obj = bpy.data.objects.new(f"Raised plate lettering {text}", data)
    obj.location = xyz(at)
    obj.rotation_euler = (pi / 2, 0, 0)
    obj.data.materials.append(mats["ink"])
    bpy.context.collection.objects.link(obj)


def platform(center: P, size: P, mats: Mats) -> None:
    x, y, z = center
    X, Y, Z = size
    for u in (-0.38, 0, 0.38):
        slab(
            "Oak bearer",
            (x + u * X, y, z + 0.22 * Z),
            (0.15 * X, Y, 0.43 * Z),
            mats["wood_edge"],
            0.026,
        )
    for i in range(5):
        t = (i + 0.5) / 5 - 0.5
        slab(
            "Sawcut oak deck slat",
            (x, y + t * Y, z + 0.67 * Z),
            (X, 0.187 * Y, 0.39 * Z),
            mats["wood"],
            0.023,
        )
    for u in (-0.38, 0.38):
        for v in (-0.39, 0.39):
            q = (x + u * X, y + v * Y, z + 0.865 * Z)
            rod(
                "Recessed deck bolt", q, (q[0], q[1], q[2] + 0.020), 0.042, mats["dark"]
            )


def grounds(m: Mats, dressed: bool) -> None:
    slab("Lime mortar courtyard bed", (0, 2, -0.25), (25, 24, 0.39), m["mortar"])
    for i in range(-4, 5):
        for j in range(-4, 5):
            mat = "paver_alt" if (i + 3 * j) % 5 == 0 else "paver"
            slab(
                "Cut field paving stone",
                (1.63 * i, 1.63 * j, -0.075),
                (1.605, 1.605, 0.150),
                m[mat],
                0.018,
            )
    slab(
        "Masonry pavilion bench", (0, 4.6, 0.33), (13.25, 0.71, 0.76), m["stone"], 0.027
    )
    slab(
        "Pavilion bench cap", (0, 4.535, 0.745), (13.50, 0.87, 0.157), m["wall"], 0.025
    )
    for row in (0, 1):
        for i in range(-5, 6):
            slab(
                "Chisel-faced skirting block",
                (1.16 * i + 0.57 * row, 4.235, 0.17 + 0.30 * row),
                (1.135, 0.10, 0.273),
                m["stone" if i % 4 else "paver_alt"],
                0.017,
            )
    for x in (-4.8, 4.8):
        slab(
            "Pavilion limestone pier shoe",
            (x, 4.24, 0.59),
            (0.79, 0.78, 0.33),
            m["stone"],
            0.033,
        )
        slab(
            "Weathered cedar pavilion post",
            (x, 4.24, 3.11),
            (0.48, 0.51, 4.70),
            m["wood"],
            0.037,
        )
    for y in (4.04, 4.54):
        slab(
            "Cedar transverse beam",
            (0, y, 4.99),
            (11.7, 0.26, 0.28),
            m["wood_edge"],
            0.026,
        )
    if dressed:
        for x, y in ((4.34, 1.93), (3.91, 2.78), (-4.20, 2.47)):
            slab(
                "Spare dressed field stone",
                (x, y, 0.17),
                (0.78, 0.62, 0.34),
                m["stone"],
                0.032,
            )
        slab(
            "Folded restoration canvas",
            (4.64, 0.995, 0.15),
            (0.83, 0.54, 0.22),
            m["canvas"],
            0.055,
        )
        slab(
            "Low background garden wall",
            (0, 7.9, 1.26),
            (17, 0.77, 2.54),
            m["wall"],
            0.058,
        )
    for position, size, power in (
        ((-3.7, -3.1, 7.8), 5.1, 34),
        ((3.3, 2.9, 5.7), 4.4, 21),
        ((3.3, -4.6, 3.6), 4.4, 11),
    ):
        light = area(xyz(position), size * UNIT, power)
        light.rotation_euler = (
            (Vector(xyz((0, 0, 1.35))) - light.location)
            .to_track_quat("-Z", "Y")
            .to_euler()
        )


def survey_bar(
    name: str, points: tuple[P, P], colors: list[str], covered: bool, m: Mats
) -> Record:
    a, b = map(Vector, points)
    direction = (b - a).normalized()
    mid = (a + b) / 2
    rod("Rigid survey carrier", a, b, 0.056, m["steel"])
    offsets = (-0.24, 0.24) if name == "upper" else (-0.33, -0.16, 0.16, 0.33)
    width = 0.112 if name == "upper" else 0.059
    silver = []
    for offset in offsets:
        p = mid + offset * direction
        rod(
            "Silver carrier-identity collar",
            p - width * direction / 2,
            p + width * direction / 2,
            0.080,
            m["silver"],
        )
        silver.append(tuple(p))
    gold = []
    for offset in (0.422, 0.559):
        p = a + offset * direction
        rod(
            "Gold indexed-end ring",
            p - 0.035 * direction,
            p + 0.035 * direction,
            0.087,
            m["gold"],
        )
        gold.append(tuple(p))
    for p, color in zip((a, b), colors, strict=True):
        ball(f"Fixed {color} target on {name} bar", p, m[color])
    outer = []
    if covered:
        for p, normal in ((a, -direction), (b, direction)):
            boot(p, normal, m)
            outer.append(tuple(p + normal * (BOOT_LENGTH + 0.027)))
    return {
        "part": name,
        "colors": colors,
        "centers": [tuple(a), tuple(b)],
        "silver": silver,
        "gold": gold,
        "outer": outer,
        "covered": covered,
    }


def colors_for(name: str, state: str) -> list[str]:
    row = DATA["reference"][name]
    colors = [row["indexed_color"], row["free_color"]]
    return colors[::-1] if state == f"exchange_{name}_balls" else colors


def open_bar(role: int, state: str, m: Mats) -> Record:
    name = "upper" if role == 1 else "lower"
    angle = 0.20 if role == 1 else pi + 0.50
    y = 0.10 if role == 1 else -0.04
    z = 0.725
    a = (-cos(angle), y - sin(angle), z)
    b = (cos(angle), y + sin(angle), z)
    platform((0, y, 0.014), (3.53, 2.17, 0.55), m)
    for t in (-0.52, 0.52):
        slab(
            "Padded storage vee block",
            (t * cos(angle), y + t * sin(angle), 0.553),
            (0.32, 0.34, 0.241),
            m["cup"],
            0.031,
        )
    return {"bars": [survey_bar(name, (a, b), colors_for(name, state), False, m)]}


def mount(state: str, m: Mats) -> Record:
    slab(
        "Masoned survey plinth",
        (0.24, 0.28, 0.401),
        (3.04, 2.10, 0.802),
        m["stone"],
        0.057,
    )
    slab(
        "Beveled survey plinth cap",
        (0.24, 0.28, 0.845),
        (3.20, 2.25, 0.153),
        m["paver_alt"],
        0.048,
    )
    post = Vector((0.90, 1.07, 0))
    slab("Steel holdfast", (0.90, 1.07, 1.9), (0.19, 0.21, 2.05), m["steel"], 0.015)
    slab(
        "Bolted holdfast flange",
        (0.90, 1.07, 0.955),
        (0.44, 0.41, 0.074),
        m["dark"],
        0.024,
    )
    for x in (0.75, 1.05):
        for y in (0.94, 1.20):
            rod(
                "Weathered holdfast bolt", (x, y, 0.991), (x, y, 1.041), 0.044, m["cup"]
            )
    bars = []
    for name, raw in REF_STATIONS.items():
        pts = tuple((x, y, z + REF_HEIGHT) for x, y, z in raw)
        z = pts[0][2]
        t = Vector((0, 0, z - 0.158))
        rod("Jig support fork from behind", t, t + post, 0.065, m["steel"])
        slab(
            "Symmetric center clamp",
            (0, 0, z - 0.091),
            (0.213, 0.216, 0.147),
            m["steel"],
            0.022,
        )
        if name == "lower" and state == "turn_lower_carrier":
            pts = pts[::-1]
        bars.append(survey_bar(name, pts, colors_for(name, state), True, m))
    return {"bars": bars}


def socket_closeup(state: str, m: Mats) -> Record:
    sockets = {}
    for name, local_z in (
        ("upper", REF_STATIONS["upper"][0][2]),
        ("lower", REF_STATIONS["lower"][0][2]),
    ):
        z = REF_HEIGHT + local_z
        center = Vector((0, 0, z))
        direction = Vector((1, 0, 0) if name == "upper" else (0, 1, 0))
        slab(
            "Removable fork bracket", (0, 0, z - 0.277), (0.61, 0.61, 0.14), m["steel"]
        )
        ring_sleeve(
            "Circular locating socket",
            center,
            direction,
            -0.23,
            0.23,
            0.155,
            0.21,
            m["silver"],
        )
        is_open = (name == "upper") == upper_socket(state)
        if not is_open:
            rod(
                "Coral blind cap",
                center - 0.246 * direction,
                center - 0.225 * direction,
                0.154,
                m["coral"],
            )
        slab("Socket identity plate", (0.80, -0.095, z), (0.77, 0.1, 0.23), m["plate"])
        label(name.upper(), (0.80, -0.15, z), m)
        sockets[name] = {"center": tuple(center - 0.247 * direction), "open": is_open}
    return {"sockets": sockets}


def frame_scene(role: int, state: str, m: Mats) -> Record:
    frames = {}
    for name, x, y in zip(
        "AB" if role == 4 else "CD", (-2.02, 2.02), (0.23, -0.24), strict=True
    ):
        origin = Vector((x, y, BASE_HEIGHT))
        points = {key: Vector(p) + origin for key, p in frame(name, state).items()}
        platform((x, y, 0.018), (3.10, 2.976, 0.526), m)
        for a, b in combinations(points.values(), 2):
            ray = (b - a).normalized()
            rod(
                "Welded three-dimensional survey strut",
                a + 0.132 * ray,
                b - 0.132 * ray,
                0.037,
                m["steel"],
            )
        f, g = (points[color] for color in locating_edge(name))
        center = (f + g) / 2
        direction = (g - f).normalized()
        ring_sleeve(
            "Brass locating collar",
            center,
            direction,
            -0.15,
            0.15,
            0.039,
            0.107,
            m["gold"],
        )
        supports = {}
        for color, v in points.items():
            if abs(v.z - BASE_HEIGHT) < 1e-5:
                bottom = (v.x, v.y, 0.472)
                top = (v.x, v.y, v.z - 0.075)
                rod(
                    "Level foot cup pedestal",
                    bottom,
                    (v.x, v.y, v.z - BALL),
                    0.137,
                    m["cup"],
                )
                rod(
                    "Full support cup base",
                    (v.x, v.y, v.z - BALL - 0.033),
                    (v.x, v.y, v.z - BALL),
                    0.212,
                    m["cup"],
                )
                ring_sleeve(
                    "Lifted rim of level support cup",
                    v,
                    Vector((0, 0, 1)),
                    -BALL,
                    -0.075,
                    0.175,
                    0.212,
                    m["cup"],
                )
                supports[color] = top
            ball(f"Frame {name} {color} ball", v, m[color])
        slab(
            "Cast lettered stand plate",
            (x, y - 1.511, 0.362),
            (0.54, 0.07, 0.283),
            m["plate"],
            0.026,
        )
        label(name, (x, y - 1.548, 0.361), m)
        frames[name] = {
            "centers": {k: tuple(v) for k, v in points.items()},
            "supports": supports,
            "plaque": (x, y - 1.548, 0.361),
            "locator": tuple(center),
        }
    return {"frames": frames}


def session(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    data: dict[tuple[str, int], Record] = {}

    def prepare(capture: Capture) -> Scene:
        role, state = state_for(capture.variant, capture.view.id)
        s = g.scene()
        g.configure_render(
            s, preset.width, preset.height, preset.threads, preset.samples
        )
        s.cycles.max_bounces = 4
        s.view_settings.exposure = -0.62
        s.world.use_nodes = True
        b = s.world.node_tree.nodes.get("Background")
        b.inputs["Color"].default_value = (0.31, 0.39, 0.41, 1)
        b.inputs["Strength"].default_value = 0.52
        m = palette()
        grounds(m, request.extra_clutter or preset.background_clutter)
        parts = (
            socket_closeup(state, m)
            if role == 6
            else (
                open_bar(role, state, m)
                if role < 3
                else (mount(state, m) if role == 3 else frame_scene(role, state, m))
            )
        )
        c = g.perspective(capture.view.eye, capture.view.look_at, capture.view.lens_mm)
        c.name = capture.view.name
        c.data.type = "ORTHO"
        c.data.ortho_scale = CAMERAS[role][2] * UNIT
        c.data.clip_start = 0.004
        data[(capture.variant, capture.view.id)] = {
            "role": role,
            "state": state,
            "parts": parts,
        }
        return s

    def inspect(s: Scene, c: Object, capture: Capture) -> Record:
        row = data[(capture.variant, capture.view.id)]
        width, height = s.render.resolution_x, s.render.resolution_y
        bpy.context.view_layer.update()
        graph = bpy.context.evaluated_depsgraph_get()
        d = c.matrix_world.to_quaternion() @ Vector((0, 0, -1))
        right = c.matrix_world.to_quaternion() @ Vector((1, 0, 0))
        up = right.cross(d)

        def screen(p: P) -> list[float]:
            v = world_to_camera_view(s, c, Vector(xyz(p)))
            return [round(width * v.x, 5), round(height * (1 - v.y), 5)]

        def hit_names(p: P) -> list[str]:
            center = Vector(xyz(p))
            results = []
            for x, y in (
                (0, 0),
                (0.47, 0),
                (-0.47, 0),
                (0, 0.47),
                (0, -0.47),
                (0.32, 0.32),
                (-0.32, 0.32),
                (0.32, -0.32),
                (-0.32, -0.32),
            ):
                v = center + BALL * UNIT * (right * x + up * y)
                good, _, _, _, obj, _ = s.ray_cast(graph, v - 1.75 * d, d)
                results.append(obj.name if good else "")
            return results

        px = {}
        if "bars" in row["parts"]:
            for bar in row["parts"]["bars"]:
                px[bar["part"]] = {
                    key: [screen(pt) for pt in bar[key]]
                    for key in ("centers", "gold", "silver", "outer")
                }
                px[bar["part"]]["target_rays"] = [
                    hit_names(pt) for pt in bar["centers"]
                ]
        elif "frames" in row["parts"]:
            for key, fr in row["parts"]["frames"].items():
                px[key] = {
                    k: {color: screen(point) for color, point in fr[k].items()}
                    for k in ("centers", "supports")
                }
                px[key]["plaque"] = screen(fr["plaque"])
                px[key]["locator"] = screen(fr["locator"])
                px[key]["target_rays"] = {
                    color: hit_names(point) for color, point in fr["centers"].items()
                }
        else:
            px["sockets"] = {
                name: screen(item["center"])
                for name, item in row["parts"]["sockets"].items()
            }
        return row | {
            "pixels": px,
            "dimensions": [width, height],
            "device": s.cycles.device,
            "camera_type": c.data.type,
        }

    def finish(_path: Path, captures: list[RenderedCapture]) -> Record:
        return {
            "stage": request.stage,
            "authored_layout": layout,
            "captures": [
                {
                    "variant": c.capture.variant,
                    "view": c.capture.view.id,
                    "path": c.capture.relative_path.as_posix(),
                    "sha256": c.sha256,
                    "findings": c.findings,
                }
                for c in captures
            ],
        }

    return CaptureSession(prepare, inspect, finish_pool=finish)
