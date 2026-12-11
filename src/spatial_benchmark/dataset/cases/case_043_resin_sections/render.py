"""CPU Cycles machining-fixture scene with actual circular sleeve bores."""

from collections.abc import Callable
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

from .layout import CAMERAS, UNIT, P, outline, state_for, xyz

UV = tuple[float, float]
FaceFrame = Callable[[float, float, float], P]
Frame = dict[str, Material]


def color(name: str, rgb: P, rough: float, metallic: float = 0) -> Material:
    material = bpy.data.materials.new(name)
    material.use_nodes = True
    bsdf = material.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*rgb, 1)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Specular IOR Level"].default_value = 0.16
    return material


def palette() -> Frame:
    return {
        "wall": color("Warm pale workshop paint", (0.26, 0.31, 0.285), 0.9),
        "bench": color("Machining bench, maple endgrain", (0.28, 0.138, 0.065), 0.65),
        "bench_edge": color("Oiled endgrain", (0.145, 0.066, 0.036), 0.66),
        "liner": color("Graphite rubber cutting mat", (0.042, 0.047, 0.045), 0.88),
        "jacket": color(
            "Powder-coated blue grey sleeve", (0.037, 0.077, 0.091), 0.68, 0.06
        ),
        "panel": color("Milled blued steel", (0.015, 0.030, 0.041), 0.91),
        "dark": color("Matted carbon black insert", (0.011, 0.015, 0.017), 0.87),
        "steel": color("Brushed cold rolled steel", (0.18, 0.21, 0.22), 0.51, 0.27),
        "brass": color("Brass index hardware", (0.60, 0.27, 0.026), 0.66, 0.10),
        "clay": color("Terra cotta casting resin", (0.51, 0.104, 0.030), 0.88),
        "blue": color("Blue casting resin", (0.009, 0.180, 0.71), 0.86),
        "cream": color("Bone casting resin", (0.69, 0.58, 0.40), 0.85),
        "ruler": color("Satin ivory enamel ruler", (0.59, 0.59, 0.49), 0.6),
        "ink": color("Charcoal engraved fill", (0.015, 0.018, 0.019), 0.71),
        "etch": color("Pale etching fill", (0.78, 0.75, 0.62), 0.58),
        "tool": color("Workshop keeper", (0.16, 0.182, 0.162), 0.77),
    }


def direct(obj: Object) -> Object:
    obj.visible_shadow = False
    obj.visible_diffuse = False
    obj.visible_glossy = False
    obj.visible_transmission = False
    obj.visible_volume_scatter = False
    return obj


def mesh(
    name: str, points: list[P], faces: list[tuple[int, ...]], material: Material
) -> Object:
    data = bpy.data.meshes.new(name)
    data.from_pydata(points, [], faces)
    data.update()
    obj = bpy.data.objects.new(name, data)
    data.materials.append(material)
    bpy.context.collection.objects.link(obj)
    return obj


def flat(name: str, points: list[P], material: Material) -> Object:
    return mesh(name, [xyz(p) for p in points], [tuple(range(len(points)))], material)


def slab(name: str, p: P, size: P, material: Material, bevel: float = 0) -> Object:
    return cube(name, xyz(p), tuple(t * UNIT for t in size), material, bevel * UNIT)


def frame(side: int) -> FaceFrame:
    def transform(u: float, z: float, d: float) -> P:
        if side == 1:
            return (-d, 12 - u, z)
        if side == 2:
            return (12 + d, u, z)
        if side == 3:
            return (12 - u, 12 + d, z)
        return (u, -d, z)

    return transform


def face_quad(
    name: str,
    transform: FaceFrame,
    bounds: tuple[float, float, float, float],
    d: float,
    material: Material,
) -> Object:
    u, U, z, Z = bounds
    return flat(
        name,
        [transform(x, y, d) for x, y in [(u, z), (U, z), (U, Z), (u, Z)]],
        material,
    )


def label(
    name: str,
    value: str,
    position: P,
    size: float,
    turns: tuple[int, int, int],
    material: Material,
) -> Object:
    data = bpy.data.curves.new(name, "FONT")
    data.body = value
    data.size = size * UNIT
    data.align_x = "CENTER"
    data.align_y = "CENTER"
    obj = bpy.data.objects.new(name, data)
    obj.location = xyz(position)
    obj.rotation_euler = tuple(degrees * pi / 180 for degrees in turns)
    bpy.context.collection.objects.link(obj)
    data.materials.append(material)
    return direct(obj)


def side_block(
    name: str,
    side: int,
    u: float,
    z: float,
    d: float,
    size: P,
    material: Material,
    bevel: float = 0,
) -> Object:
    width, height, depth = size
    dimensions = (depth, width, height) if side in (1, 2) else (width, depth, height)
    return slab(name, frame(side)(u, z, d), dimensions, material, bevel)


def ring(
    name: str,
    side: int,
    u: float,
    z: float,
    inner: float,
    outer: float,
    offsets: tuple[float, float],
    material: Material,
    square_outer: bool = False,
) -> Object:
    transform = frame(side)
    count = 64
    geometry = []
    for loop, (radius, d) in enumerate(zip((inner, outer), offsets, strict=True)):
        for i in range(count):
            angle = 2 * pi * i / count
            x, y = cos(angle), sin(angle)
            step = (
                radius / max(abs(x), abs(y)) if square_outer and loop == 1 else radius
            )
            geometry.append(xyz(transform(u + step * x, z + step * y, d)))
    faces = [
        (i, (i + 1) % count, count + (i + 1) % count, count + i) for i in range(count)
    ]
    return mesh(name, geometry, faces, material)


def pin(
    name: str,
    side: int,
    u: float,
    z: float,
    d: float,
    radius: float,
    depth: float,
    material: Material,
) -> Object:
    obj = cylinder(
        name, xyz(frame(side)(u, z, d)), radius * UNIT, depth * UNIT, material
    )
    obj.rotation_euler = (0, pi / 2, 0) if side in (1, 2) else (pi / 2, 0, 0)
    return obj


def puck_name(index: int) -> str:
    return ("Clay wedge", "Blue wedge", "Ivory wedge")[index]


def billet(state: Record, m: Frame) -> list[Object]:
    outline_xy = [(0, 0), (12, 0), (12, 12), (0, 12)]
    layers = [[0, 0, 0], state["lower"], state["upper"], [16, 0, 0]]
    solids = []
    for index, color_name in enumerate(("clay", "blue", "cream")):
        points = []
        for a, b, c in layers[index : index + 2]:
            points.extend(xyz((x, y, a + b * x + c * y)) for x, y in outline_xy)
        sides = [(k, (k + 1) % 4, 4 + (k + 1) % 4, 4 + k) for k in range(4)]
        faces = [(3, 2, 1, 0), (4, 5, 6, 7), *sides]
        solids.append(direct(mesh(puck_name(index), points, faces, m[color_name])))
    return solids


def key_points(name: str, x: float, y: float, radius: float) -> list[UV]:
    count, angle = {"round": (40, 0), "square": (4, pi / 4), "diamond": (4, 0)}[name]
    return [
        (
            x + radius * cos(angle + 2 * pi * i / count),
            y + radius * sin(angle + 2 * pi * i / count),
        )
        for i in range(count)
    ]


def shop(m: Frame, dressed: bool) -> None:
    slab(
        "Solid maple fabrication counter",
        (6, 6, -2.25),
        (60, 56, 2.6),
        m["bench"],
        0.35,
    )
    slab("Rubber machine mat", (6, 6, -0.91), (29, 29, 0.34), m["liner"], 0.13)
    slab("Cast steel locator base", (6, 6, -0.42), (14.9, 14.9, 0.72), m["steel"], 0.10)
    for x in (-0.9, 12.9):
        for y in (-0.9, 12.9):
            cylinder(
                "Machine base socket screw",
                xyz((x, y, 0.02)),
                UNIT * 0.24,
                UNIT * 0.15,
                m["dark"],
            )
    if dressed:
        for x, y in [(-9, -7), (21, 20)]:
            slab("Steel setup block", (x, y, -0.35), (3.0, 2.0, 0.9), m["tool"], 0.11)
            slab(
                "Ground upper face of setup block",
                (x, y, 0.13),
                (2.78, 1.78, 0.07),
                m["steel"],
                0.05,
            )
        for x in (-46, 58):
            slab("Workshop wall", (x, 6, 16), (0.8, 57, 45), m["wall"], 0.15)
        for y in (-46, 58):
            slab("Workshop wall", (6, y, 16), (57, 0.8, 45), m["wall"], 0.15)
    for position, energy, diameter in [
        ((-7, -6, 36), 24, 25),
        ((18, 4, 33), 19, 25),
        ((6, 20, 27), 18, 23),
    ]:
        lamp = area(xyz(position), diameter * UNIT, energy)
        lamp.rotation_euler = (
            (Vector(xyz((6, 6, 7))) - lamp.location).to_track_quat("-Z", "Y").to_euler()
        )
    for p in ((-19, 6, 12), (31, 6, 12), (6, -19, 12), (6, 31, 12)):
        lamp = area(xyz(p), 18 * UNIT, 4.0)
        lamp.rotation_euler = (
            (Vector(xyz((6, 6, 8))) - lamp.location).to_track_quat("-Z", "Y").to_euler()
        )


def sleeve(layout: Record, state: Record, m: Frame) -> dict[int, Record]:
    notes: dict[int, Record] = {}
    for side in (1, 2, 3, 4):
        transform = frame(side)
        side_block(
            "Opaque jacket bottom rail",
            side,
            6,
            0.16,
            0.115,
            (12.45, 0.32, 0.38),
            m["jacket"],
            0.04,
        )
        side_block(
            "Opaque jacket upper rail",
            side,
            6,
            15.85,
            0.115,
            (12.45, 0.30, 0.38),
            m["jacket"],
            0.04,
        )
        for u in (-0.14, 12.14):
            side_block(
                "Jacket folded side rail",
                side,
                u,
                8,
                0.23,
                (0.43, 16.5, 0.75),
                m["jacket"],
                0.075,
            )
            for z in (0.69, 15.31):
                pin(
                    "Captive dark screw seat",
                    side,
                    u + (0.47 if u < 0 else -0.47),
                    z,
                    0.205,
                    0.13,
                    0.085,
                    m["dark"],
                )
        if side == 4:
            side_block(
                "Opaque datum side",
                side,
                6,
                8,
                0.085,
                (12.25, 15.92, 0.20),
                m["jacket"],
            )
            notes[side] = {
                "ruler": ruler(side, 5.34, m),
                "pointer": pointer(state["height"], m),
            }
            continue
        witness = layout["witnesses"][side - 1]
        u = 1.0 if side == 2 else 11.0
        radius = layout["hole_radius"]
        outer = 0.193
        holes = (
            state.get("round_holes", witness["holes"])
            if side == 1
            else witness["holes"]
        )
        side_block(
            "Flanged inspection insert",
            side,
            u - 0.56,
            8,
            0.080,
            (0.64, 16, 0.19),
            m["dark"],
        )
        side_block(
            "Flanged inspection insert",
            side,
            u + 0.56,
            8,
            0.080,
            (0.64, 16, 0.19),
            m["dark"],
        )
        for U0, U1 in ((-0.10, u - 0.67), (u + 0.67, 12.10)):
            side_block(
                "Opaque sleeve cladding",
                side,
                (U0 + U1) / 2,
                8,
                0.063,
                (U1 - U0, 16, 0.15),
                m["jacket"],
            )
        face_quad(
            "Port insert left bore shoulder",
            transform,
            (u - 0.245, u - outer + 0.002, 0, 16),
            0.165,
            m["dark"],
        )
        face_quad(
            "Port insert right bore shoulder",
            transform,
            (u + outer - 0.002, u + 0.245, 0, 16),
            0.165,
            m["dark"],
        )
        for low, high in zip(
            [0, *[z + outer for z in holes]],
            [*[z - outer for z in holes], 16],
            strict=True,
        ):
            face_quad(
                "Port insert bridge",
                transform,
                (u - outer - 0.05, u + outer + 0.05, low, high),
                0.164,
                m["dark"],
            )
        for z in holes:
            ring(
                "Port insert undrilled corners",
                side,
                u,
                z,
                outer,
                outer,
                (0.164, 0.164),
                m["dark"],
                True,
            )
            ring(
                "Milled inspection port liner",
                side,
                u,
                z,
                radius,
                outer,
                (0.113, 0.164),
                m["steel"],
            )
            ring(
                "Straight black inspection bore",
                side,
                u,
                z,
                radius,
                radius,
                (0, 0.113),
                m["dark"],
            )
        cap = [
            transform(x, z, 0.204) for x, z in key_points(witness["id"], u, 15.31, 0.30)
        ]
        flat("Stamped brass index key", cap, m["brass"])
        notes[side] = {
            "badge": [witness["id"], transform(u, 15.31, 0.204)],
            "ruler": ruler(side, u + (1.52 if side == 2 else -1.52), m),
            "ports": [transform(u, z, 0) for z in holes],
            "port_radius": radius,
        }
    return notes


def ruler(side: int, u: float, m: Frame) -> list[P]:
    transform = frame(side)
    side_block(
        "Common datum measuring blade",
        side,
        u,
        8,
        0.177,
        (1.12, 16.10, 0.12),
        m["ruler"],
        0.035,
    )
    for step in range(65):
        z = step / 4
        length = 0.45 if step % 8 == 0 else (0.33 if step % 4 == 0 else 0.19)
        start = u - 0.53
        thickness = 0.030 if step % 4 == 0 else 0.018
        face_quad(
            "Engraved ruler tick",
            transform,
            (start, start + length, z - thickness / 2, z + thickness / 2),
            0.238,
            m["ink"],
        )
        if step % 8 == 0:
            show = z + (0.16 if step == 0 else (-0.17 if step == 64 else 0))
            label(
                "Engraved ruler number",
                str(step // 4),
                transform(u + 0.22, show, 0.240),
                0.30,
                CAMERAS[side][3],
                m["ink"],
            )
    return [transform(u - 0.31, k, 0.238) for k in (2, 4, 6, 8, 10, 12, 14)]


def pointer(z: float, m: Frame) -> P:
    transform = frame(4)
    shape = [
        (5.92, z),
        (6.50, z - 0.14),
        (8.32, z - 0.14),
        (8.32, z + 0.14),
        (6.50, z + 0.14),
    ]
    direct(
        flat(
            "Brass pointed saw level index",
            [transform(u, h, 0.258) for u, h in shape],
            m["brass"],
        )
    )
    label(
        "Pointer legend",
        "SAW DATUM",
        transform(7.33, z, 0.26),
        0.189,
        CAMERAS[4][3],
        m["ink"],
    )
    return transform(5.92, z, 0.258)


def plan(layout: Record, state: Record, m: Frame) -> Record:
    slab(
        "Opaque machined plan plate",
        (6, 6, 16.08),
        (12.26, 12.26, 0.22),
        m["panel"],
        0.018,
    )
    for start in (-0.24, 12.24):
        slab(
            "Raised mounting edge",
            (start, 6, 16.14),
            (0.37, 12.86, 0.47),
            m["steel"],
            0.052,
        )
        slab(
            "Raised mounting edge",
            (6, start, 16.14),
            (12.28, 0.37, 0.47),
            m["steel"],
            0.052,
        )

    def rect(name: str, x: float, X: float, y: float, Y: float) -> Object:
        return flat(
            name,
            [(x, y, 16.194), (X, y, 16.194), (X, Y, 16.194), (x, Y, 16.194)],
            m["etch"],
        )

    def box_outline(
        name: str, bounds: list[float], ink: float, paint_only: bool
    ) -> None:
        x, X, y, Y = bounds
        bands = [
            (x - ink, X + ink, y - ink, y + ink),
            (x - ink, X + ink, Y - ink, Y + ink),
            (x - ink, x + ink, y + ink, Y - ink),
            (X - ink, X + ink, y + ink, Y - ink),
        ]
        for band in bands:
            obj = rect(name, *band)
            if paint_only:
                direct(obj)

    box_outline("Coordinate frame engraved on top face", [0, 12, 0, 12], 0.013, False)
    for k in range(1, 12):
        for start, end in ((0.019, 0.182), (11.818, 11.981)):
            rect("Plan pitch tick", k - 0.012, k + 0.012, start, end)
            rect("Plan pitch tick", start, end, k - 0.012, k + 0.012)
    marks = {}
    for key, (x, y) in {
        "round": (0.31, 1),
        "square": (11.69, 1),
        "diamond": (1, 11.69),
    }.items():
        flat(
            "Brass registration key on top lip",
            [(u, v, 16.202) for u, v in key_points(key, x, y, 0.26)],
            m["brass"],
        )
        marks[key] = [(x, y, 16.202), 0.26]
    outlines = {}
    for letter, outer in layout["panel_bounds"].items():
        bounds = outline(outer, state["rotate"])
        x, X, y, Y = bounds
        box_outline("Scribed sample outline", bounds, 0.023, True)
        label(
            "Scribed sample letter",
            letter,
            ((x + X) / 2, (y + Y) / 2, 16.196),
            0.60,
            (0, 0, 0),
            m["etch"],
        )
        outlines[letter] = [(x, y, 16.194), (X, Y, 16.194)]
    return {
        "frame": [(0, 0, 16.194), (12, 12, 16.194)],
        "plan_keys": marks,
        "outlines": outlines,
    }


def session(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    notes: dict[tuple[str, int], Record] = {}
    objects: dict[tuple[str, int], list[Object]] = {}

    def prepare(capture: Capture) -> Scene:
        role, name = state_for(capture.variant, capture.view.id)
        node = layout["states"][name]
        scene = g.scene()
        g.configure_render(
            scene, preset.width, preset.height, preset.threads, preset.samples
        )
        scene.cycles.use_denoising = True
        if role < 5:
            scene.render.resolution_x = 1230 if preset.width > 1000 else 740
            scene.render.resolution_y = 1450 if preset.width > 1000 else 870
        scene.cycles.max_bounces = 4
        scene.world.use_nodes = True
        background = scene.world.node_tree.nodes.get("Background")
        background.inputs["Color"].default_value = (0.29, 0.34, 0.37, 1)
        background.inputs["Strength"].default_value = 0.45
        m = palette()
        shop(m, request.extra_clutter or preset.background_clutter)
        key = (capture.variant, capture.view.id)
        objects[key] = billet(node, m)
        side_notes = sleeve(layout, node, m)
        plan_notes = plan(layout, node, m)
        _, _, scale, angles = CAMERAS[role]
        camera = g.perspective(
            capture.view.eye, capture.view.look_at, capture.view.lens_mm
        )
        camera.name = capture.view.name
        camera.data.type = "ORTHO"
        camera.data.sensor_fit = "HORIZONTAL"
        camera.data.ortho_scale = scale
        camera.rotation_euler = tuple(k * pi / 180 for k in angles)
        notes[key] = {
            "role": role,
            "state": name,
            "observed": plan_notes if role == 5 else side_notes[role],
        }
        return scene

    def inspect(scene: Scene, camera: Object, capture: Capture) -> Record:
        key = (capture.variant, capture.view.id)
        row = notes[key]
        size = (scene.render.resolution_x, scene.render.resolution_y)
        bpy.context.view_layer.update()
        graph = bpy.context.evaluated_depsgraph_get()

        def project(coord: P) -> list[float]:
            p = world_to_camera_view(scene, camera, Vector(xyz(coord)))
            return [round(p.x * size[0], 5), round((1 - p.y) * size[1], 5)]

        findings = row["observed"]
        witnessed = {}
        for name in ("ports", "ruler", "frame"):
            if name in findings:
                witnessed[name] = [project(p) for p in findings[name]]
        if "badge" in findings:
            witnessed["badge"] = [findings["badge"][0], project(findings["badge"][1])]
        if "pointer" in findings:
            witnessed["pointer"] = project(findings["pointer"])
        if "outlines" in findings:
            witnessed["outlines"] = {
                name: [project(p) for p in points]
                for name, points in findings["outlines"].items()
            }
            witnessed["plan_keys"] = {
                name: project(key[0]) for name, key in findings["plan_keys"].items()
            }
        if "ports" in findings:
            samples = []
            direction = camera.matrix_world.to_quaternion() @ Vector((0, 0, -1))
            tangent = camera.matrix_world.to_quaternion() @ Vector((1, 0, 0))
            up = Vector((0, 0, 1))
            for p in findings["ports"]:
                hits = []
                center = Vector(xyz(p))
                for k in range(25):
                    theta = pi * k / 12
                    offset = 0 if k == 24 else 0.96 * UNIT * findings["port_radius"]
                    point = center + offset * (tangent * cos(theta) + up * sin(theta))
                    hit, where, _, _, obj, _ = scene.ray_cast(
                        graph, point - 0.3 * direction, direction
                    )
                    hits.append(
                        [obj.name if hit else "", [round(float(z), 6) for z in where]]
                    )
                samples.append(hits)
            witnessed["port_ray_casts"] = samples
        return row | {
            "pixels": witnessed,
            "size": list(size),
            "device": scene.cycles.device,
            "camera_type": camera.data.type,
            "resin_mesh_vertices_m": {
                obj.name: [
                    [float(value) for value in obj.matrix_world @ v.co]
                    for v in obj.data.vertices
                ]
                for obj in objects[key]
            },
        }

    def finish(_root: Path, captures: list[RenderedCapture]) -> Record:
        return {
            "stage": request.stage,
            "authored_layout": layout,
            "captures": [
                {
                    "variant": result.capture.variant,
                    "view": result.capture.view.id,
                    "path": result.capture.relative_path.as_posix(),
                    "sha256": result.sha256,
                    "findings": result.findings,
                }
                for result in captures
            ],
        }

    return CaptureSession(prepare, inspect, finish_pool=finish)
