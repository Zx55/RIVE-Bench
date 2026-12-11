"""CPU Cycles photographs of the rectangular five-face stone shell."""

from collections.abc import Callable
from math import ceil, cos, pi, sin
from pathlib import Path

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

from .geometry import compute
from .layout import P, ROLES, UNIT, alteration, state_for, xyz

Chart = Callable[[float, float, float], P]
Mats = dict[str, Material]
# The painted surveying layers stand at most 0.12 mm from the physical planar solid.
COAT = 0.0008


def matte(label: str, rgb: P, contrast: float = 0) -> Material:
    m = bpy.data.materials.new(label)
    m.use_nodes = True
    tree = m.node_tree
    shader = tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = (*rgb, 1)
    shader.inputs["Roughness"].default_value = 0.86
    shader.inputs["Specular IOR Level"].default_value = 0.16
    if contrast:
        texture = tree.nodes.new("ShaderNodeTexNoise")
        texture.inputs["Scale"].default_value = 5.4
        texture.inputs["Detail"].default_value = 4
        ramp = tree.nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].color = (*(c * (1 - contrast) for c in rgb), 1)
        ramp.color_ramp.elements[1].color = (*(c * (1 + contrast) for c in rgb), 1)
        tree.links.new(texture.outputs["Fac"], ramp.inputs["Fac"])
        tree.links.new(ramp.outputs["Color"], shader.inputs["Base Color"])
    return m


def palette() -> Mats:
    params = {
        "body": ((0.228, 0.206, 0.163), 0.09),
        "tile0": ((0.32, 0.282, 0.214), 0.31),
        "tile1": ((0.294, 0.272, 0.203), 0.26),
        "tile2": ((0.36, 0.31, 0.244), 0.25),
        "tile3": ((0.32, 0.30, 0.229), 0.26),
        "floor": ((0.241, 0.223, 0.204), 0.25),
        "wall": ((0.22, 0.245, 0.222), 0.34),
        "cradle": ((0.19, 0.119, 0.075), 0.39),
        "joint": ((0.181, 0.181, 0.154), 0),
        "green": ((0.098, 0.236, 0.183), 0.17),
        "deep_green": ((0.058, 0.120, 0.095), 0),
        "light_green": ((0.148, 0.302, 0.235), 0.11),
        "ruler": ((0.028, 0.039, 0.042), 0.05),
        "white": ((0.75, 0.72, 0.58), 0),
        "brass": ((0.52, 0.341, 0.117), 0.05),
        "blue": ((0.019, 0.228, 0.68), 0),
        "blue_center": ((0.059, 0.46, 0.83), 0),
        "red": ((0.65, 0.056, 0.021), 0),
        "red_center": ((0.93, 0.165, 0.038), 0),
        "dark": ((0.052, 0.074, 0.066), 0),
    }
    return {name: matte(name, *pair) for name, pair in params.items()}


def camera_only(obj: Object) -> Object:
    obj.visible_diffuse = False
    obj.visible_glossy = False
    obj.visible_transmission = False
    obj.visible_volume_scatter = False
    obj.visible_shadow = False
    return obj


def slab(name: str, point: P, dimensions: P, mat: Material, bevel: float = 0) -> Object:
    return cube(name, xyz(point), xyz(dimensions), mat, bevel * UNIT)


def face_map(face: str, width: float, depth: float) -> Chart:
    if face == "front":
        return lambda u, z, o: (u, -o, z)
    if face == "back":
        return lambda u, z, o: (width - u, depth + o, z)
    if face == "left":
        return lambda u, z, o: (-o, depth - u, z)
    return lambda u, z, o: (width + o, u, z)


def quad(
    name: str,
    chart: Chart,
    span: tuple[float, float, float, float],
    y: float,
    m: Material,
) -> Object:
    a, b, c, d = span
    coords = [xyz(chart(u, z, y)) for u, z in ((a, c), (b, c), (b, d), (a, d))]
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(coords, [], [(0, 1, 2, 3)])
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    mesh.materials.append(m)
    bpy.context.collection.objects.link(obj)
    return camera_only(obj)


def disk(
    name: str, chart: Chart, u: float, z: float, r: float, layer: float, mat: Material
) -> None:
    count = 48
    around = [
        xyz(
            chart(
                u + r * cos(2 * pi * i / count), z + r * sin(2 * pi * i / count), layer
            )
        )
        for i in range(count)
    ]
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(around, [], [tuple(range(count))])
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    obj.data.materials.append(mat)
    bpy.context.collection.objects.link(obj)
    camera_only(obj)


def typography(
    face: str, name: str, text: str, p: P, size: float, mat: Material
) -> None:
    data = bpy.data.curves.new(name, "FONT")
    data.body = text
    data.size = size * UNIT
    data.align_x = "CENTER"
    data.align_y = "CENTER"
    obj = bpy.data.objects.new(name, data)
    obj.data.materials.append(mat)
    obj.location = xyz(p)
    obj.rotation_euler = (
        pi / 2,
        0,
        {"front": 0, "back": pi, "left": -pi / 2, "right": pi / 2}[face],
    )
    bpy.context.collection.objects.link(obj)
    camera_only(obj)


def tile_finish(
    face: str, chart: Chart, width: float, height: float, mats: Mats
) -> None:
    for i in range(ceil(width)):
        for j in range(ceil(height)):
            a, b = i + 0.019, min(i + 1, width) - 0.019
            c, d = j + 0.019, min(j + 1, height) - 0.019
            key = f"tile{(2 * i + 3 * j + (j * i) % 3) % 4}"
            quad(
                f"Flush limestone course on {face}",
                chart,
                (a, b, c, d),
                COAT * 0.15,
                mats[key],
            )


def strap(chart: Chart, u: float, height: float, square: bool, mats: Mats) -> None:
    top = min(height - 0.12, 7.76)
    quad(
        "Painted cast-green repair key",
        chart,
        (u - 0.115, u + 0.115, 0.15, top),
        COAT * 0.29,
        mats["deep_green"],
    )
    quad(
        "Green repair key inset",
        chart,
        (u - 0.091, u + 0.091, 0.17, top - 0.025),
        COAT * 0.34,
        mats["green"],
    )
    for z in (0.37, 2.27, 4.20, 6.14, 7.63):
        disk(
            "Flush brass rivet witness", chart, u, z, 0.047, COAT * 0.51, mats["brass"]
        )
    if square:
        quad(
            "Square incised corner repair",
            chart,
            (u - 0.179, u + 0.179, 1.18, 1.54),
            COAT * 0.59,
            mats["brass"],
        )
        quad(
            "Square repair inset",
            chart,
            (u - 0.073, u + 0.073, 1.28, 1.44),
            COAT * 0.69,
            mats["dark"],
        )
    else:
        disk(
            "Round incised corner repair",
            chart,
            u,
            1.36,
            0.178,
            COAT * 0.59,
            mats["brass"],
        )
        disk("Round repair inset", chart, u, 1.36, 0.073, COAT * 0.69, mats["dark"])


def graduations(
    face: str, chart: Chart, column: float, height: float, m: Mats
) -> list[P]:
    quad(
        "Flush witness graduation plaque",
        chart,
        (column - 0.088, column + 0.088, 0.20, height - 0.10),
        COAT * 0.42,
        m["ruler"],
    )
    found = []
    for mark in range(1, ceil(height)):
        if mark >= height - 0.12:
            continue
        z = float(mark)
        quad(
            "Pale transverse ruler mark",
            chart,
            (column - 0.087, column + 0.085, z - 0.020, z + 0.020),
            COAT * 0.58,
            m["white"],
        )
        disk(
            "Small steel survey fastener",
            chart,
            column,
            z + 0.15,
            0.028,
            COAT * 0.58,
            m["joint"],
        )
        typography(
            face,
            "Incised metre-course numeral",
            str(mark),
            chart(column, z + 0.091, COAT * 0.69),
            0.138,
            m["white"],
        )
        found.append(chart(column, z, COAT * 0.58))
    return found


def stud(chart: Chart, u: float, z: float, name: str, r: float, m: Mats) -> P:
    disk(
        "Metal ring of flush survey stud",
        chart,
        u,
        z,
        r * 1.13,
        COAT * 0.61,
        m["brass"],
    )
    disk("Colored flush survey stud", chart, u, z, r * 0.91, COAT * 0.73, m[name])
    disk("Colored center mark", chart, u, z, r * 0.37, COAT * 0.81, m[name + "_center"])
    return chart(u, z, 0)


def inlay(chart: Chart, key: str, bounds: list[float], m: Mats) -> None:
    a, b, c, d = bounds
    quad(
        "Flush glazed restoration inlay",
        chart,
        (a, b, c, d),
        COAT * 0.41,
        m["deep_green"],
    )
    quad(
        "Pale border of flush inlay",
        chart,
        (a + 0.017, b - 0.017, c + 0.017, d - 0.017),
        COAT * 0.50,
        m["brass"],
    )
    quad(
        "Green glaze inside the bronze keyline",
        chart,
        (a + 0.030, b - 0.030, c + 0.028, d - 0.028),
        COAT * 0.60,
        m["green"],
    )
    typography(
        "front",
        "Inlaid letter",
        key,
        chart((a + b) / 2, (c + d) / 2, COAT * 0.71),
        0.195,
        m["white"],
    )


def venue(m: Mats, dressed: bool) -> None:
    slab(
        "Continuous paved conservation courtyard",
        (6, 1, -0.23),
        (34, 28, 0.45),
        m["floor"],
    )
    for i in range(-3, 9):
        for j in range(-4, 6):
            slab(
                "Individual cut courtyard flagstone",
                (1.81 * i, 1.82 * j, -0.037),
                (1.78, 1.79, 0.069),
                m["tile2"] if (i + j) % 6 else m["tile1"],
                0.015,
            )
    if dressed:
        slab(
            "Walled garden farther south",
            (8, -23.0, 2.7),
            (29, 0.55, 5.4),
            m["wall"],
            0.053,
        )
        slab(
            "Low terrace retaining course",
            (8, 25.3, 0.55),
            (28, 0.66, 1.1),
            m["tile1"],
            0.045,
        )
        slab(
            "Low terrace coping", (8, 25.32, 1.12), (28, 0.83, 0.16), m["tile2"], 0.037
        )
        slab(
            "Far limewashed pavilion wall",
            (21, 2.8, 5.17),
            (0.71, 25, 10.34),
            m["wall"],
            0.042,
        )
        for height in (0.34, 0.94, 1.55, 2.15):
            for index in range(-3, 7):
                slab(
                    "Back wall rectangular plinth courses",
                    (20.61, 1.16 * index + (0.52 if height > 0.95 else 0), height),
                    (0.14, 1.135, 0.558),
                    m["tile2"] if index % 3 else m["tile1"],
                    0.030,
                )
        slab(
            "Limestone back-wall chair rail",
            (20.53, 1.4, 2.54),
            (0.30, 13.8, 0.199),
            m["tile3"],
            0.031,
        )
        for y in (3.62, 4.55):
            slab(
                "Wooden conservation rack upright",
                (17.40, y, 2.9),
                (0.20, 0.17, 5.65),
                m["cradle"],
                0.025,
            )
        for z in (0.62, 1.38, 2.14, 2.9, 3.66, 4.42, 5.18):
            slab(
                "Wood conservation rack crossbar",
                (17.28, 4.09, z),
                (0.14, 1.07, 0.121),
                m["cradle"],
                0.014,
            )
        for z in (0.29, 0.92):
            slab(
                "Crated pale stone repair stock",
                (16.8, -1.05, z),
                (1.30, 1.45, 0.555),
                m["cradle"],
                0.043,
            )
            for relief in (-0.42, 0, 0.42):
                slab(
                    "Crate board edging",
                    (16.13, -1.05 + relief, z),
                    (0.14, 0.14, 0.53),
                    m["cradle"],
                    0.017,
                )
        slab(
            "Stone offcut resting on restoration crate",
            (16.83, -0.88, 1.35),
            (0.74, 0.68, 0.28),
            m["tile3"],
            0.026,
        )
        for x, y in ((-2.53, 2.98), (16.42, -2.2), (16.19, 2.9)):
            slab(
                "Spare cut repair stone",
                (x, y, 0.32),
                (1.05, 0.80, 0.63),
                m["tile3"],
                0.035,
            )
    for p, target, size, power in (
        ((4, -10, 6), (7, 0, 2), 6.2, 63),
        ((6, 16, 7), (7, 3, 3), 6.6, 51),
        ((-12, 1.3, 8), (0, 1.5, 4), 5.8, 46),
    ):
        obj = area(xyz(p), size * UNIT, power)
        obj.rotation_euler = (
            (Vector(xyz(target)) - obj.location).to_track_quat("-Z", "Y").to_euler()
        )


def build_parts(state: str, data: Record, mats: Mats) -> Record:
    world = data | alteration(state)
    W, D, H = [float(world[name]) for name in ("width", "depth", "height")]
    body = camera_only(
        slab(
            "Exact five exposed cuboid faces",
            (W / 2, D / 2, H / 2),
            (W, D, H),
            mats["body"],
        )
    )
    charts = {name: face_map(name, W, D) for name in ("front", "back", "left", "right")}
    for name, chart in charts.items():
        tile_finish(name, chart, W if name in ("front", "back") else D, H, mats)
    strap(charts["front"], 0.134, H, True, mats)
    strap(charts["back"], W - 0.134, H, False, mats)
    strap(charts["left"], 0.142, H, False, mats)
    strap(charts["left"], D - 0.142, H, True, mats)
    rules = {
        name: graduations(name, charts[name], u, H, mats)
        for name, u in (("front", 3.775), ("back", 1.28), ("left", 0.74))
    }
    blue = stud(charts["front"], *world["blue"], "blue", 0.086, mats)
    x, z = world["red"]
    red = stud(charts["back"], W - x, z, "red", 0.153, mats)
    patches = compute(alteration(state))["patches"]
    for name, bounds in patches.items():
        inlay(charts["front"], name, bounds, mats)
    vertices = [body.matrix_basis @ vertex.co for vertex in body.data.vertices]
    actual = [
        max(v[j] for v in vertices) - min(v[j] for v in vertices) for j in range(3)
    ]
    return {
        "width": W,
        "depth": D,
        "height": H,
        "blue": blue,
        "red": red,
        "patches": patches,
        "rulers": rules,
        "body_m": actual,
        "key_y": [0, D],
        "coat_m": COAT * UNIT,
    }


def session(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    data: dict[tuple[str, int], Record] = {}

    def prepare(capture: Capture) -> Scene:
        role, state = state_for(capture.variant, capture.view.id)
        frame = ROLES[role]
        amount = (
            frame.width if request.stage != "prototype" else round(frame.width * 0.60)
        )
        height = round(frame.height() * amount / frame.width)
        s = g.scene()
        g.configure_render(s, amount, height, preset.threads, preset.samples)
        s.cycles.max_bounces = 3
        s.view_settings.exposure = -0.30
        s.world.use_nodes = True
        b = s.world.node_tree.nodes.get("Background")
        b.inputs["Color"].default_value = (0.32, 0.33, 0.31, 1)
        b.inputs["Strength"].default_value = 0.61
        mats = palette()
        venue(mats, request.extra_clutter or preset.background_clutter)
        parts = build_parts(state, layout, mats)
        c = g.perspective(capture.view.eye, capture.view.look_at, capture.view.lens_mm)
        c.name = capture.view.name
        c.data.type = "ORTHO"
        c.data.sensor_fit = "HORIZONTAL"
        c.data.ortho_scale = (frame.right - frame.left) * UNIT
        c.data.clip_start = 0.006
        data[(capture.variant, capture.view.id)] = {
            "parts": parts,
            "role": role,
            "state": state,
            "face": frame.face,
        }
        return s

    def inspect(s: Scene, c: Object, capture: Capture) -> Record:
        row = data[(capture.variant, capture.view.id)]
        w, h = s.render.resolution_x, s.render.resolution_y
        bpy.context.view_layer.update()
        parts = row["parts"]
        chart = face_map(row["face"], parts["width"], parts["depth"])
        face_width = parts["depth"] if row["face"] == "left" else parts["width"]

        def project(p: P) -> list[float]:
            v = world_to_camera_view(s, c, Vector(xyz(p)))
            return [round(v.x * w, 5), round((1 - v.y) * h, 5)]

        marks = {
            "face_rectangle": [
                project(chart(0, 0, 0)),
                project(chart(face_width, parts["height"], 0)),
            ],
            "ruler": [project(p) for p in parts["rulers"][row["face"]]],
        }
        if row["face"] == "front":
            marks["blue"] = project(parts["blue"])
            marks["inlays"] = {
                name: [project(chart(x, z, 0)), project(chart(X, Z, 0))]
                for name, (x, X, z, Z) in parts["patches"].items()
            }
        elif row["face"] == "back":
            marks["red"] = project(parts["red"])
        return row | {
            "marks": marks,
            "size": [w, h],
            "device": s.cycles.device,
            "camera_type": c.data.type,
        }

    def finish(_output: Path, captures: list[RenderedCapture]) -> Record:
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
