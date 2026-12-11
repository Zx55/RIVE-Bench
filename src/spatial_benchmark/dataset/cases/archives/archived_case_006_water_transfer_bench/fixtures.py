"""Build the water bench's material, vessel, and plumbing geometry."""

from dataclasses import dataclass
from math import cos, pi, sin

import bpy
from mathutils import Vector

from spatial_benchmark.blender.objects import cube, cylinder
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.case import Point
from spatial_benchmark.dataset.cases.archives.archived_case_006_water_transfer_bench.layout import (
    PORT_X_BY_HEIGHT,
)

Obj = bpy.types.Object
Mat = bpy.types.Material
Color = tuple[float, float, float]

TANK_WIDTH, TANK_FRONT = 0.48, -0.245
RECEIVER_WIDTH, RECEIVER_FRONT = 0.85, -0.27
CAP_RADIUS = 0.032
WATER_MARK_Y = TANK_FRONT + 0.014
RAIL_FACE = 0.38


def surface(name: str, rgb: Color, roughness: float = 0.48, metallic: float = 0) -> Mat:
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    shader = mat.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = (*rgb, 1)
    shader.inputs["Roughness"].default_value = roughness
    shader.inputs["Metallic"].default_value = metallic
    return mat


def glass(
    name: str, ior: float, rgb: Color, roughness: float, volume: bool = False
) -> Mat:
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    tree = mat.node_tree
    tree.nodes.clear()
    out = tree.nodes.new("ShaderNodeOutputMaterial")
    optical = tree.nodes.new("ShaderNodeBsdfGlass")
    optical.inputs["Color"].default_value = (*rgb, 1)
    optical.inputs["IOR"].default_value = ior
    optical.inputs["Roughness"].default_value = roughness
    tree.links.new(optical.outputs[0], out.inputs["Surface"])
    if volume:
        absorption = tree.nodes.new("ShaderNodeVolumeAbsorption")
        absorption.inputs["Color"].default_value = (0.19, 0.74, 0.78, 1)
        absorption.inputs["Density"].default_value = 0.90
        tree.links.new(absorption.outputs[0], out.inputs["Volume"])
    return mat


def materials() -> dict[str, Mat]:
    palette = {
        "wall": ((0.43, 0.44, 0.38), 0.86, 0),
        "floor": ((0.24, 0.27, 0.24), 0.78, 0),
        "panel": ((0.18, 0.245, 0.23), 0.72, 0),
        "rack": ((0.11, 0.17, 0.145), 0.71, 0.35),
        "rail": ((0.07, 0.105, 0.099), 0.70, 0.36),
        "seam": ((0.57, 0.55, 0.43), 0.63, 0.12),
        "enamel": ((0.16, 0.25, 0.24), 0.46, 0.14),
        "lightmetal": ((0.43, 0.48, 0.43), 0.35, 0.57),
        "brass": ((0.51, 0.32, 0.12), 0.37, 0.53),
        "copper": ((0.46, 0.18, 0.061), 0.39, 0.48),
        "rubber": ((0.024, 0.034, 0.029), 0.70, 0),
        "Triangle": ((0.33, 0.156, 0.051), 0.65, 0.10),
        "Ring": ((0.067, 0.18, 0.17), 0.65, 0.1),
        "type": ((0.90, 0.83, 0.65), 0.54, 0),
        "Red": ((0.48, 0.029, 0.022), 0.54, 0.05),
        "Green": ((0.028, 0.27, 0.089), 0.53, 0.05),
        "Blue": ((0.023, 0.14, 0.42), 0.52, 0.05),
        "Yellow": ((0.66, 0.43, 0.028), 0.53, 0.05),
        "clay": ((0.37, 0.18, 0.11), 0.8, 0),
        "poly": ((0.066, 0.12, 0.18), 0.64, 0),
    }
    sight_back = surface("Backlit frosted sight diffuser", (0.58, 0.61, 0.56), 0.78)
    reflector = sight_back.node_tree.nodes.get("Principled BSDF")
    reflector.inputs["Emission Color"].default_value = (0.61, 0.67, 0.63, 1)
    reflector.inputs["Emission Strength"].default_value = 0.37
    sight_guide = surface("Ivory sight diffuser edge", (0.73, 0.75, 0.67), 0.76)
    guide_shader = sight_guide.node_tree.nodes.get("Principled BSDF")
    guide_shader.inputs["Emission Color"].default_value = (0.68, 0.73, 0.63, 1)
    guide_shader.inputs["Emission Strength"].default_value = 0.53
    return {name: surface(name, *spec) for name, spec in palette.items()} | {
        "sight_back": sight_back,
        "sight_guide": sight_guide,
        "clear": glass("Clear polycarbonate panels", 1.48, (0.94, 0.97, 0.94), 0.025),
        "water": glass(
            "One lightly tinted test water",
            1.333,
            (0.79, 0.94, 0.92),
            0.018,
            volume=True,
        ),
    }


def drilled_plate(
    name: str,
    center: Point,
    size: Point,
    holes: list[tuple[Point, float]],
    material: Mat,
) -> Obj:
    p = cube(name, center, size, material, 0)
    for pos, radius in holes:
        bit = cylinder("Circular boring tool", pos, radius, size[2] + 0.05, material)
        modifier = p.modifiers.new("Open drill bore", "BOOLEAN")
        modifier.operation = "DIFFERENCE"
        modifier.object = bit
        bpy.context.view_layer.objects.active = p
        bpy.ops.object.modifier_apply(modifier=modifier.name)
        bpy.data.objects.remove(bit, do_unlink=True)
    return p


def axial(name: str, xyz: Point, radius: float, depth: float, mat: Mat) -> Obj:
    obj = cylinder(name, xyz, radius, depth, mat)
    obj.rotation_euler.x = pi / 2
    return obj


def text(name: str, label: str, xyz: Point, size: float, mat: Mat) -> Obj:
    curve = bpy.data.curves.new(name, "FONT")
    curve.body = label
    curve.align_x = "CENTER"
    curve.align_y = "CENTER"
    curve.size = size
    curve.extrude = 0.00017
    curve.materials.append(mat)
    obj = bpy.data.objects.new(name, curve)
    bpy.context.collection.objects.link(obj)
    obj.location = xyz
    obj.rotation_euler.x = pi / 2
    return obj


def pipe(
    name: str, path: list[Point], axis: Point, outer: float, inner: float, mat: Mat
) -> Obj:
    """Sweep a hollow tube along a path in the plane normal to axis."""
    radial = Vector(axis)
    spine = list(map(Vector, path))
    ring_n = 24
    vertices = []
    for i, point in enumerate(spine):
        tangent = (
            spine[min(i + 1, len(spine) - 1)] - spine[max(0, i - 1)]
        ).normalized()
        lateral = tangent.cross(radial)
        for radius in (outer, inner):
            for j in range(ring_n):
                angle = 2 * pi * j / ring_n
                delta = radius * (radial * cos(angle) + lateral * sin(angle))
                vertices.append(tuple(point + delta))

    def index(i: int, ring: int, j: int) -> int:
        return (i * 2 + ring) * ring_n + j % ring_n

    faces = []
    for i in range(len(spine) - 1):
        for j in range(ring_n):
            for layer in (0, 1):
                f = (
                    index(i, layer, j),
                    index(i, layer, j + 1),
                    index(i + 1, layer, j + 1),
                    index(i + 1, layer, j),
                )
                faces.append(f if layer == 0 else f[::-1])
    for i in (0, len(spine) - 1):
        for j in range(ring_n):
            f = (index(i, 0, j), index(i, 1, j), index(i, 1, j + 1), index(i, 0, j + 1))
            faces.append(f if i == 0 else f[::-1])
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    mesh.materials.append(mat)
    for polygon in mesh.polygons:
        polygon.use_smooth = True
    return obj


def plaque(
    station: str, x: float, y: float, z: float, scale: float, m: dict[str, Mat]
) -> Obj:
    width = 0.32 if station == "receiver" else 0.15
    color = m[station.capitalize()] if station in ("triangle", "ring") else m["panel"]
    tag = cube(
        f"{station} equipment tag",
        (x, y, z),
        (width * scale, 0.012, 0.105 * scale),
        color,
        0.006,
    )
    if station == "triangle":
        coords = [(-0.030, -0.021), (0.030, -0.021), (0, 0.026)]
        mesh = bpy.data.meshes.new("Triangle badge")
        mesh.from_pydata(
            [(x + dx * scale, y - 0.007, z + dz * scale) for dx, dz in coords],
            [],
            [(0, 1, 2)],
        )
        marker = bpy.data.objects.new("Cream triangle", mesh)
        bpy.context.collection.objects.link(marker)
        mesh.materials.append(m["type"])
    elif station == "ring":
        pipe(
            "Cream ring",
            [(x, y - 0.005, z), (x, y - 0.009, z)],
            (1, 0, 0),
            0.026 * scale,
            0.016 * scale,
            m["type"],
        )
    else:
        text(
            "Receiver equipment label",
            "RECEIVER",
            (x, y - 0.0068, z),
            0.035 * scale,
            m["type"],
        )
    return tag


def vent(name: str, x: float, top: float, m: dict[str, Mat]) -> Obj:
    radius = 0.037
    bend = [
        (
            x,
            -0.13 - radius * (1 - cos(t * pi / 16)),
            top + 0.055 + radius * sin(t * pi / 16),
        )
        for t in range(9)
    ]
    path = [(x, -0.13, top - 0.009), *bend, (x, -0.224, top + 0.092)]
    return pipe(f"{name} open vent", path, (1, 0, 0), 0.012, 0.008, m["brass"])


@dataclass(frozen=True)
class Tank:
    pane: Obj | None
    water: Obj


def vessel(
    name: str, x: float, bottom: float, m: dict[str, Mat], visible: bool, area_m2: float
) -> Tank:
    width = TANK_WIDTH if visible else RECEIVER_WIDTH
    front = TANK_FRONT if visible else RECEIVER_FRONT
    depth = area_m2 / width
    rear = front + 0.014 + depth
    top = 1.55 if visible else 1.608
    inner_f = front + 0.014
    midy = (inner_f + rear) / 2
    lip = 0.010
    brass = m["lightmetal"]
    panel = m["clear"] if visible else m["enamel"]
    drilled_plate(
        f"{name} lower plate",
        (x, midy, bottom - 0.009),
        (width + 0.027, depth + 0.035, 0.018),
        [((x, -0.16, bottom - 0.009), 0.014)],
        brass,
    )
    drilled_plate(
        f"{name} top plate",
        (x, midy, top),
        (width + 0.027, depth + 0.035, 0.018),
        [((x + 0.148, -0.13, top), 0.009)],
        brass,
    )
    center_z = (bottom + top) / 2
    for side in (-1, 1):
        cube(
            f"{name} side wall",
            (x + side * (width / 2 + lip / 2), midy, center_z),
            (lip, depth + lip, top - bottom),
            panel,
            0.001,
        )
    cube(
        f"{name} rear wall",
        (x, rear + lip / 2, center_z),
        (width + 0.013, lip, top - bottom),
        m["sight_back"] if visible else m["panel"],
        0.002,
    )
    face = cube(
        f"{name} front {'pane' if visible else 'opaque shell'}",
        (x, front + 0.006, center_z),
        (width + 0.014, 0.012, top - bottom),
        panel,
        0.002,
    )
    if not visible:
        for height, x_port in PORT_X_BY_HEIGHT.items():
            tool = axial(
                "Outlet boring tool",
                (x_port, front + 0.005, height / 1000),
                0.022,
                0.08,
                brass,
            )
            cut = face.modifiers.new("Port bore beneath removable cap", "BOOLEAN")
            cut.operation = "DIFFERENCE"
            cut.object = tool
            bpy.context.view_layer.objects.active = face
            bpy.ops.object.modifier_apply(modifier=cut.name)
            bpy.data.objects.remove(tool, do_unlink=True)
    for z in (bottom + 0.012, top - 0.008):
        cube(
            f"{name} front fastening band",
            (x, front - 0.006, z),
            (width + 0.047, 0.027, 0.051),
            brass,
            0.007,
        )
        for side in (-1, 1):
            axial(
                "Front band bolt",
                (x + side * (width / 2 - 0.026), front - 0.022, z),
                0.010,
                0.009,
                m["panel"],
            )
    if visible:
        plaque(name, x, front - 0.014, top - 0.10, 1.0, m)
        for direction in (-1, 1):
            cube(
                "Inner edge of plain sight diffuser",
                (x + direction * (width / 2 - 0.031), rear - 0.003, center_z),
                (0.008, 0.004, top - bottom - 0.045),
                m["sight_guide"],
                0,
            )
    else:
        plaque(name, x - 0.222, front - 0.014, top - 0.108, 0.92, m)
    water = cube(
        f"{name} water volume",
        (x, midy, bottom + 0.1),
        (width - 0.002, depth - 0.003, 0.2),
        m["water"],
        0,
    )
    water["inner_floor_m"] = bottom
    tube = pipe(
        f"{name} through-base standpipe",
        [(x, -0.16, 0.305), (x, -0.16, bottom + 0.005)],
        (1, 0, 0),
        0.025,
        0.013,
        brass,
    )
    sleeve = pipe(
        f"{name} dry-break socket shell",
        [(x, -0.16, 0.288), (x, -0.16, 0.352)],
        (1, 0, 0),
        0.044,
        0.014,
        m["brass"],
    )
    plaque(name, x, -0.300, 0.423, 0.85, m)
    tube["reaches_internal_water"] = True
    sleeve["contains_bore"] = tube.name
    vent(name, x + 0.148, top, m)
    return Tank(face if visible else None, water)


def set_level(tank: Tank, level_mm: int) -> None:
    floor = float(tank.water["inner_floor_m"])
    top = level_mm / 1000
    tank.water.dimensions.z = top - floor
    tank.water.location.z = (top + floor) / 2


def capped_ports(m: dict[str, Mat], assignment: Record) -> dict[str, Obj]:
    objects = {}
    for label, height in assignment.items():
        x, z = PORT_X_BY_HEIGHT[height], height / 1000
        pipe(
            f"Outlet {label} flange",
            [(x, RECEIVER_FRONT, z), (x, RECEIVER_FRONT - 0.027, z)],
            (1, 0, 0),
            CAP_RADIUS,
            0.022,
            m["lightmetal"],
        )
        outer = axial(
            f"Outlet {label} colored face",
            (x, RECEIVER_FRONT - 0.036, z),
            0.025,
            0.026,
            m[label],
        )
        outer["height_mm"] = height
        outer["rim_radius_mm"] = round(CAP_RADIUS * 1000)
        objects[str(height)] = outer
    return objects


def hose_supply(
    name: str, start_x: float, end_x: float, m: dict[str, Mat]
) -> tuple[Obj, ...]:
    y, low, radius = -0.16, 0.095, 0.110
    bend_l = [
        (
            start_x + radius * (1 - cos(i * pi / 18)),
            y,
            low + radius * (1 - sin(i * pi / 18)),
        )
        for i in range(10)
    ]
    bend_r = [
        (
            end_x - radius * (1 - cos(i * pi / 18)),
            y,
            low + radius * (1 - sin(i * pi / 18)),
        )
        for i in range(9, -1, -1)
    ]
    hose = pipe(
        f"Continuous hose to {name}",
        [(start_x, y, 0.31), *bend_l, *bend_r, (end_x, y, 0.31)],
        (0, 1, 0),
        0.027,
        0.012,
        m["rubber"],
    )
    active = tuple(
        pipe(
            f"{name} seated quick-connect collar",
            [(x, y, 0.248), (x, y, 0.308)],
            (1, 0, 0),
            0.045,
            0.014,
            m["lightmetal"],
        )
        for x in (start_x, end_x)
    )
    return (hose, *active)


def sealed_caps(stations: dict[str, float], m: dict[str, Mat]) -> dict[str, Obj]:
    return {
        name: cylinder(
            f"{name} sealed copper cap", (x, -0.16, 0.285), 0.047, 0.042, m["copper"]
        )
        for name, x in stations.items()
        if name != "receiver"
    }
