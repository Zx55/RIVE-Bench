"""Render two-layer ceramic bodies, open shelves and the fitted frame on CPU."""

from collections.abc import Iterator
from dataclasses import dataclass
from math import pi, radians, sin
from pathlib import Path
from typing import Self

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

from .geometry import PARTS, boundary, feasibility
from .layout import role_state

Point2 = tuple[float, float]
Point3 = tuple[float, float, float]
Rect = tuple[float, float, float, float]
Materials = dict[str, Material]

COLORS = {
    "fireclay": (0.40, 0.236, 0.129),
    "ceramic": (0.760, 0.656, 0.461),
    "pigment": (0.025, 0.206, 0.166),
    "red": (0.460, 0.102, 0.053),
    "frame": (0.10, 0.18, 0.135),
    "mat": (0.235, 0.28, 0.224),
    "plate": (0.36, 0.392, 0.340),
    "spacer": (0.435, 0.388, 0.297),
    "wood0": (0.248, 0.155, 0.103),
    "wood1": (0.281, 0.179, 0.119),
    "wood2": (0.262, 0.165, 0.108),
    "ink": (0.028, 0.036, 0.027),
    "metal": (0.281, 0.285, 0.237),
    "brass": (0.425, 0.324, 0.158),
    "gasket": (0.091, 0.112, 0.084),
}

CAM_WIDTH = {1: 0.857, 2: 0.578, 3: 0.578, 4: 0.907, 5: 0.857}


def materials() -> Materials:
    result = {}
    for name, color in COLORS.items():
        material = bpy.data.materials.new(name)
        material.use_nodes = True
        tree = material.node_tree
        main = tree.nodes["Principled BSDF"]
        main.inputs["Base Color"].default_value = (*color, 1)
        main.inputs["Roughness"].default_value = {
            "ceramic": 0.51,
            "pigment": 0.49,
            "metal": 0.38,
            "brass": 0.51,
        }.get(name, 0.76)
        if name in {"metal", "brass"}:
            main.inputs["Metallic"].default_value = 0.34
        if name in {"fireclay", "ceramic", "spacer"} or name.startswith("wood"):
            wood = name.startswith("wood")
            coord = tree.nodes.new("ShaderNodeTexCoord")
            stretch = tree.nodes.new("ShaderNodeVectorMath")
            stretch.operation = "MULTIPLY"
            stretch.inputs[1].default_value = (14, 0.27, 1) if wood else (1, 1, 1)
            grain = tree.nodes.new("ShaderNodeTexNoise")
            grain.inputs["Scale"].default_value = 48 if wood else 148
            grain.inputs["Detail"].default_value = 4 if wood else 2
            ramp = tree.nodes.new("ShaderNodeValToRGB")
            bounds = (0.66, 1.14) if wood else (0.81, 1.06)
            for i, f in enumerate(bounds):
                ramp.color_ramp.elements[i].color = (*(f * c for c in color), 1)
            tree.links.new(coord.outputs["Object"], stretch.inputs[0])
            tree.links.new(stretch.outputs[0], grain.inputs["Vector"])
            tree.links.new(grain.outputs["Fac"], ramp.inputs[0])
            tree.links.new(ramp.outputs[0], main.inputs["Base Color"])
            bump = tree.nodes.new("ShaderNodeBump")
            bump.inputs["Strength"].default_value = 0.21 if wood else 0.115
            bump.inputs["Distance"].default_value = 0.0025 if wood else 0.00038
            tree.links.new(grain.outputs["Fac"], bump.inputs["Height"])
            tree.links.new(bump.outputs["Normal"], main.inputs["Normal"])
        result[name] = material
    return result


def cuboid(
    name: str, rect: Rect, z: float, thick: float, mat: Material, bevel: float = 0
) -> Object:
    x, y, u, v = rect
    return cube(
        name,
        ((x + u) / 2, (y + v) / 2, z - thick / 2),
        (u - x, v - y, thick),
        mat,
        bevel,
    )


def mesh_object(
    name: str, vertices: list[Point3], faces: list[tuple[int, ...]], mat: Material
) -> Object:
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    item = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(item)
    item.data.materials.append(mat)
    return item


def extrusion(
    name: str, xy: list[Point2], low: float, high: float, mat: Material
) -> Object:
    n = len(xy)
    a = [(*p, low) for p in xy]
    b = [(*p, high) for p in xy]
    faces = [
        tuple(reversed(range(n))),
        tuple(range(n, 2 * n)),
        *((i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)),
    ]
    return mesh_object(name, a + b, faces, mat)


def cut(target: Object, cutter: Object) -> None:
    bpy.context.view_layer.objects.active = target
    boolean = target.modifiers.new("Through-bore", "BOOLEAN")
    boolean.operation = "DIFFERENCE"
    boolean.solver = "EXACT"
    boolean.object = cutter
    bpy.ops.object.modifier_apply(modifier=boolean.name)
    bpy.data.objects.remove(cutter, do_unlink=True)


def font(text: str, position: Point3, size: float, mat: Material) -> None:
    data = bpy.data.curves.new(text, "FONT")
    data.body = text
    data.size = size
    data.align_x = data.align_y = "CENTER"
    item = bpy.data.objects.new(text, data)
    item.location = position
    bpy.context.collection.objects.link(item)
    data.materials.append(mat)


def plaque(
    text: str, position: Point3, width: float, size: float, mats: Materials
) -> None:
    x, y, z = position
    dy = 0.83 * size
    cuboid(
        "Solid brass workshop label",
        (x - width / 2, y - dy, x + width / 2, y + dy),
        z,
        0.0035,
        mats["brass"],
        0.0007,
    )
    font(text, (x, y, z + 0.00035), size, mats["ink"])


def screw(x: float, y: float, z: float, radius: float, mats: Materials) -> None:
    cylinder("Flush steel fastener", (x, y, z), radius, 0.0015, mats["metal"])
    handle = cuboid(
        "Recessed slot finish",
        (x - radius * 0.77, y - 0.0004, x + radius * 0.77, y + 0.0004),
        z + 0.00081,
        0.00013,
        mats["gasket"],
    )
    handle.rotation_euler.z = 0.46


@dataclass(frozen=True)
class Placement:
    x: float
    y: float
    top: float
    width: float
    rear: bool
    total_depth: float

    def point(self: Self, x: float, y: float, depth: float = 0) -> Point3:
        if self.rear:
            return (
                self.x + (self.width - x) * 0.001,
                self.y + y * 0.001,
                self.top + (depth - self.total_depth) * 0.001,
            )
        return self.x + x * 0.001, self.y + y * 0.001, self.top - depth * 0.001


def lip_levels(node: Record, code: str | None) -> list[int]:
    if code is None:
        return []
    return [node["slot_stations"][i] for i in node["profiles"][code]]


def outline(
    node: Record, w: float, recess: str | None, lip: str | None, notch: bool
) -> list[Point2]:
    path = [(0, 0), (w, 0)]
    h = node["tongue_width"] / 2
    t = node["tongue_depth"]
    for y in lip_levels(node, lip):
        path.extend([(w, y - h), (w + t, y - h), (w + t, y + h), (w, y + h)])
    path.append((w, node["height"]))
    if notch:
        n0, n1 = node["common_notch"]
        y = node["height"]
        path.extend([(n1, y), (n1, y - 11), (n0, y - 11), (n0, y)])
    path.append((0, node["height"]))
    h = node["slot_clear_width"] / 2
    t = node["pocket_depth"]
    for y in reversed(lip_levels(node, recess)):
        path.extend([(0, y + h), (t, y + h), (t, y - h), (0, y - h)])
    return path


def layer(
    name: str,
    points: list[Point2],
    place: Placement,
    span: tuple[float, float],
    mat: Material,
) -> Object:
    xy = [place.point(x, y)[:2] for x, y in points]
    if place.rear:
        xy.reverse()
    low, high = sorted(place.point(0, 0, d)[2] for d in span)
    return extrusion(name, xy, low, high, mat)


def rect_corners(w: float, h: float) -> list[Point2]:
    return [(0, 0), (w, 0), (w, h), (0, h)]


def glaze_tracks(
    node: Record, place: Placement, data: Record, mat: Material, key: str
) -> Record:
    z = -0.095
    w = place.width
    h = node["stripe_halfwidth"]
    records = {}
    ends = ("left_end", "right_end")
    cycle = -1 if key in ends else PARTS.index(key)
    start = 1 - 38 / w if key == ends[0] else 0
    stop = 38 / w if key == ends[1] else 1
    samples = (("left", 0.017), ("right", 0.983))
    for i, (name, (a, b)) in enumerate(data.items()):
        bot, top = boundary(name, a, node), boundary(name, b, node)
        turn = 0 if cycle < 0 else 1 if (cycle + i) % 2 else -1

        def ordinate(t: float) -> float:
            return (
                bot + (top - bot) * (3 * t**2 - 2 * t**3) + turn * 4 * sin(pi * t) ** 2
            )

        n = 90
        positions = [start + (stop - start) * j / n for j in range(n + 1)]
        points = [
            place.point(w * t, ordinate(t) + side * h, z)
            for side in (-1, 1)
            for t in positions
        ]
        faces = [(j, j + 1, n + 2 + j, n + 1 + j) for j in range(n)]
        mesh_object("Cured teal sign glaze", points, faces, mat)
        records[name] = {
            side: {
                "sample_xyz": [
                    place.point(w * t, ordinate(t) + q, z) for q in (-h, 0, h)
                ],
                "chart_x_mm": w * t,
                "nominal_edge_center_mm": bot if side == "left" else top,
                "interior_at_sample_mm": ordinate(t),
            }
            for side, t in samples
            if start <= t <= stop
        }
    return records


def body(
    node: Record,
    place: Placement,
    key: str,
    edges: tuple[str | None, str | None],
    mats: Materials,
) -> Record:
    d0 = node["front_thickness"]
    d1 = place.total_depth
    w, h = place.width, node["height"]
    loose = key in PARTS
    face = layer(
        "Glazed ceramic slab",
        outline(node, w, None, None, loose),
        place,
        (0, d0),
        mats["ceramic"],
    )
    backing = layer(
        "Solid fireclay backing",
        outline(node, w, *edges, loose),
        place,
        (d0, d1),
        mats["fireclay"],
    )
    holes = {}
    q = d1 if place.rear else 0
    if loose:
        for name, p, radius in (
            ("square", node["common_key"], 5.85),
            ("round", node["id_round_hole"][key], 5.32),
        ):
            x, y, z = place.point(*p, q)
            for layer_value in (face, backing):
                if name == "square":
                    r = radius * 0.001
                    tool = cuboid(
                        "Square bore cutter",
                        (x - r, y - r, x + r, y + r),
                        z + 0.026,
                        0.052,
                        mats["ink"],
                    )
                else:
                    tool = cylinder(
                        "Round bore cutter",
                        (x, y, z),
                        radius * 0.001,
                        0.052,
                        mats["ink"],
                    )
                cut(layer_value, tool)
            holes[name] = {"xyz": (x, y, z), "mm": list(p), "radius_mm": radius}
    result = {
        "place": [place.x, place.y, place.top, w, place.rear, place.total_depth],
        "outline_xyz": [place.point(x, y, q) for x, y in rect_corners(w, h)],
        "notch_xyz": [place.point(x, h, q) for x in node["common_notch"]]
        if loose
        else [],
        "through_holes": holes,
        "depth_mm": [d0, d1],
    }
    if place.rear:
        slots = []
        for side, code in zip(("recess", "lip"), edges, strict=True):
            if code is None:
                continue
            for j, y in enumerate(node["slot_stations"]):
                present = j in node["profiles"][code]
                if side == "recess":
                    x0 = node["pocket_depth"] / 2
                    target = [
                        place.point(x0, y, d0),
                        place.point(node["pocket_depth"], y, d1),
                        place.point(0, y, d0),
                    ]
                else:
                    x0 = w + node["tongue_depth"] / 2
                    target = [
                        place.point(x0, y, d1),
                        place.point(w, y, d1),
                        place.point(w + node["tongue_depth"], y, d1),
                    ]
                slots.append(
                    {
                        "side": side,
                        "station": j,
                        "present": present,
                        "target_xyz": target,
                        "measurement_xyz": place.point(
                            x0, y, d1 if side == "lip" or not present else d0
                        ),
                        "back_edge_ref_xyz": place.point(
                            0 if side == "recess" else w, y, d1
                        ),
                    }
                )
        result["slots"] = slots
    else:
        segments = (
            node["face_stripes"][key]
            if loose
            else {
                c: [v, v]
                for c, v in node["starts" if key == "left_end" else "ends"].items()
            }
        )
        result["paint"] = glaze_tracks(node, place, segments, mats["pigment"], key)
    return result


def frame(role: int, node: Record, mats: Materials) -> Record:
    rear = role == 1
    gap = 4 * node["tile_width"] * 0.001
    end = node["fixed_end_width"]
    width = gap + 2 * end * 0.001
    y = -node["height"] * 0.0005
    x = -width / 2
    depth = node["front_thickness"] + node["back_thickness"]
    top = 0.060 if rear else 0.052
    cuboid(
        "Real sign restoration frame",
        (x - 0.032, y - 0.036, -x + 0.032, -y + 0.05),
        0.026,
        0.029,
        mats["frame"],
        0.004,
    )
    cuboid(
        "Planar fitted body seat",
        (x - 0.018, y - 0.017, -x + 0.018, -y + 0.025),
        top - depth * 0.001,
        0.013,
        mats["mat"],
        0.0014,
    )
    cuboid(
        "Upper red orientation rail",
        (x - 0.018, -y + 0.012, -x + 0.018, -y + 0.026),
        0.046,
        0.021,
        mats["red"],
        0.0011,
    )
    cuboid(
        "Locked lower seating rail",
        (x - 0.016, y - 0.013, -x + 0.016, y - 0.00024),
        0.042,
        0.025,
        mats["frame"],
        0.0011,
    )
    for xx in (x - 0.022, -x + 0.022):
        for yy in (y - 0.022, -y + 0.034):
            screw(xx, yy, 0.027, 0.0041, mats)
    live = {}
    left, right = node["fixture"]
    for j, (name, edges) in enumerate(
        (("left_end", (None, left)), ("right_end", (right, None)))
    ):
        xx = x if bool(j) == rear else -x - end * 0.001
        place = Placement(xx, y, top, end, rear, depth)
        live[name] = body(node, place, name, edges, mats)
        if rear:
            word = name.upper().replace("_", " ")
            plaque(word, (xx + end * 0.0005, -y + 0.033, 0.039), 0.081, 0.0145, mats)
    if rear:
        left_rear = x - 0.010
        cuboid(
            "Removable right-end shoe anchor",
            (left_rear - 0.008, y + 0.044, left_rear + 0.003, -y - 0.04),
            0.045,
            0.011,
            mats["metal"],
            0.0011,
        )
        for yy in (y + 0.062, -y - 0.063):
            screw(left_rear, yy, 0.046, 0.0034, mats)
    else:
        # The 8 mm front layer leaves space underneath this opaque survey insert.
        cuboid(
            "Rigid removable survey insert",
            (-gap / 2, y, gap / 2, -y),
            top - 0.00068,
            0.0068,
            mats["spacer"],
            0,
        )
        for n in range(1, 4):
            xx = -gap / 2 + n * node["tile_width"] * 0.001
            cuboid(
                "Scored removable insert divisions",
                (xx - 0.00030, y + 0.006, xx + 0.00030, -y - 0.006),
                top - 0.00060,
                0.0002,
                mats["mat"],
            )
        for xx in (-gap / 2 + 0.015, gap / 2 - 0.015):
            for yy in (y + 0.016, -y - 0.016):
                screw(xx, yy, top - 0.0007, 0.003, mats)
        for edge, sign, selector in ((-gap / 2, -1, "starts"), (gap / 2, 1, "ends")):
            for letter, bit in node[selector].items():
                location = (
                    edge + sign * 0.047,
                    y + boundary(letter, bit, node) * 0.001,
                    top + 0.00041,
                )
                font(letter, location, 0.017, mats["ink"])
    return {"bodies": live, "role_geometry": "both ends"}


def holders(role: int, node: Record, mats: Materials) -> Record:
    rear = role in (2, 3)
    order = {2: "QP", 3: "RS", 4: "RPSQ"}[role]
    depth = node["front_thickness"] + node["back_thickness"]
    w = node["tile_width"]
    y = -node["height"] * 0.0005
    top = 0.059 if rear else 0.051
    pitch = 0.230 if rear else 0.196
    bodies = {}
    for i, key in enumerate(order):
        x = (i - (len(order) - 1) / 2) * pitch - w * 0.0005
        a, b = x, x + w * 0.001
        side = 0.026 if rear else 0.019
        cuboid(
            "Interchangeable inspection holder",
            (a - side, y - 0.024, b + side, -y + 0.040),
            top - depth * 0.001,
            0.020,
            mats["frame"],
            0.0041,
        )
        cuboid(
            "Continuous fitted rubber bed",
            (a - side + 0.004, y - 0.018, b + side - 0.004, -y + 0.035),
            top - depth * 0.001 + 0.0003,
            0.006,
            mats["gasket"],
            0.0015,
        )
        cuboid(
            "Common red top datum",
            (a - 0.007, -y + 0.009, b + 0.007, -y + 0.016),
            top - 0.004,
            0.008,
            mats["red"],
            0.0007,
        )
        if not rear:
            for u, v in ((a - side + 0.002, a), (b, b + side - 0.002)):
                cuboid(
                    "Opaque side clamp over hidden backing",
                    (u, y - 0.010, v, -y + 0.006),
                    top - 0.0008,
                    0.0068,
                    mats["plate"],
                )
        for xx in (a - side + 0.010, b + side - 0.010):
            screw(xx, y - 0.013, top - depth * 0.001 + 0.002, 0.0035, mats)
        place = Placement(x, y, top, w, rear, depth)
        bodies[key] = body(node, place, key, tuple(node["part_edges"][key]), mats)
    rail = "UNDERSIDE SURVEY" if rear else "GLAZED FACES"
    if role < 4:
        plaque(rail, (0, 0.207, 0.018), 0.157, 0.0122, mats)
    return {"bodies": bodies, "role_geometry": rail}


def bench(role: int, mats: Materials, dress: bool) -> None:
    for i in range(-8, 9):
        x = i * 0.071
        p = cuboid(
            "Oiled restoration bench plank",
            (x - 0.0352, -1.3, x + 0.0352, 1.3),
            0,
            0.035,
            mats[f"wood{i % 3}"],
            0.0011,
        )
        p.rotation_euler.z = 0.012
    if not dress:
        return
    x = -CAM_WIDTH[role] * 0.457
    y = -0.213 if role in (1, 4, 5) else -0.143
    item = cuboid(
        "Parked brass scraper ferrule",
        (x - 0.0025, y - 0.018, x + 0.0092, y + 0.028),
        0.008,
        0.008,
        mats["brass"],
        0.0018,
    )
    item.rotation_euler.z = radians(24)
    item = cuboid(
        "Scraper handle",
        (x - 0.006, y + 0.020, x + 0.010, y + 0.073),
        0.013,
        0.012,
        mats["gasket"],
        0.004,
    )
    item.rotation_euler.z = radians(24)


def camera(role: int, name: str) -> Object:
    target = 0, 0.010 if role in (2, 3) else 0.005, 0.030
    elevation = 0.97 if role < 4 else 0
    cam = g.perspective((0, target[1] - elevation, 2), target, 54)
    cam.data.type = "ORTHO"
    cam.data.sensor_fit = "HORIZONTAL"
    cam.data.ortho_scale = CAM_WIDTH[role]
    cam.name = name
    return cam


def lighting(scene: Scene) -> None:
    scene.world.color = (0.083, 0.083, 0.083)
    for name, energy, angles in (
        ("Directional workshop light", 1.85, (17, -19, 14)),
        ("Weak overhead fill", 0.55, (-4, 6, 0)),
    ):
        sun = bpy.data.lights.new(name, "SUN")
        sun.energy, sun.angle = energy, 0
        item = bpy.data.objects.new(sun.name, sun)
        bpy.context.collection.objects.link(item)
        item.rotation_euler = tuple(map(radians, angles))
    scene.cycles.diffuse_bounces = 0
    scene.cycles.glossy_bounces = 0


def witness_pixels(
    scene: Scene, cam: Object, value: Record | list | tuple
) -> Record | list:
    if isinstance(value, dict):
        return {
            k: witness_pixels(scene, cam, v)
            if isinstance(v, (list, tuple, dict))
            else v
            for k, v in value.items()
        }
    if len(value) == 3 and all(type(t) in (int, float) for t in value):
        p = world_to_camera_view(scene, cam, Vector(value))
        return [
            round(p.x * scene.render.resolution_x, 6),
            round((1 - p.y) * scene.render.resolution_y, 6),
        ]
    return [
        witness_pixels(scene, cam, q) if isinstance(q, (list, tuple, dict)) else q
        for q in value
    ]


def ray_shelf(scene: Scene, cam: Object, path: Record) -> Iterator[Record]:
    forward = cam.matrix_world.to_quaternion() @ Vector((0, 0, -1))
    graph = bpy.context.evaluated_depsgraph_get()
    for key, plate in path["bodies"].items():
        for slot in plate.get("slots", []):
            p = Vector(slot["measurement_xyz"])
            hit, loc, _, _, obj, _ = scene.ray_cast(graph, p - 2 * forward, forward)
            if not hit:
                raise ValueError("The shelf witness has no physical first hit.")
            z_delta = 0.001 * plate["depth_mm"][0] - 0.001 * plate["depth_mm"][1]
            shelf = plate["place"][2] + z_delta
            top = plate["place"][2]
            yield {
                "body": key,
                "side": slot["side"],
                "station": slot["station"],
                "expected": slot["present"],
                "hit_object": obj.name,
                "top_distance_mm": round((top - loc.z) * 1000, 5),
                "shelf_distance_mm": round((shelf - loc.z) * 1000, 5),
            }


def session(layout: Record, req: RenderRequest, preset: RenderPreset) -> CaptureSession:
    observed = {}

    def prepare(cap: Capture) -> Scene:
        role, state = role_state(cap.variant, cap.view.id)
        node = layout["worlds"][state]
        feasibility(node)
        sc = g.scene()
        g.configure_render(
            sc, preset.width, preset.height, preset.threads, preset.samples
        )
        sc.render.image_settings.color_mode = "RGB"
        mats = materials()
        lighting(sc)
        bench(role, mats, req.extra_clutter or preset.background_clutter)
        record = (
            frame(role, node, mats) if role in (1, 5) else holders(role, node, mats)
        )
        camera(role, cap.view.name)
        observed[cap.variant, cap.view.id] = record | {
            "role": role,
            "world": state,
            "device": sc.cycles.device,
            "engine": sc.render.engine,
            "size_px": [preset.width, preset.height],
        }
        return sc

    def inspect(sc: Scene, cam: Object, cap: Capture) -> Record:
        src = observed[cap.variant, cap.view.id]
        bpy.context.view_layer.update()
        return src | {
            "witness_pixels": witness_pixels(sc, cam, src["bodies"]),
            "first_hits": list(ray_shelf(sc, cam, src)),
        }

    def finish(_root: Path, items: list[RenderedCapture]) -> Record:
        return {
            "stage": req.stage,
            "authored_layout": layout,
            "captures": [
                {
                    "variant": p.capture.variant,
                    "view": p.capture.view.id,
                    "path": p.capture.relative_path.as_posix(),
                    "sha256": p.sha256,
                    "findings": p.findings,
                }
                for p in items
            ],
        }

    return CaptureSession(prepare, inspect, finish_pool=finish)
