"""Solid construction details and materials for the basin site."""

from collections.abc import Sequence
from math import pi, tau, cos, sin

import bpy
from bpy.types import Material, Object
from mathutils import Vector

from spatial_benchmark.blender.objects import cube

from .layout import P3

Mats = dict[str, Material]


def material(name: str, rgb: P3, grain: float, metallic: float = 0) -> Material:
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    p = m.node_tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value = (*rgb, 1)
    p.inputs["Roughness"].default_value = 0.8 if metallic < 0.1 else 0.55
    p.inputs["Specular IOR Level"].default_value = 0.17
    p.inputs["Metallic"].default_value = metallic
    if grain:
        nodes = m.node_tree.nodes
        noise = nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = 11
        noise.inputs["Detail"].default_value = 4
        inp = nodes.new("ShaderNodeTexCoord")
        ramp = nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].color = (*(c * (1 - grain) for c in rgb), 1)
        ramp.color_ramp.elements[1].color = (*(c * (1 + grain) for c in rgb), 1)
        m.node_tree.links.new(inp.outputs["Object"], noise.inputs["Vector"])
        m.node_tree.links.new(noise.outputs["Fac"], ramp.inputs[0])
        m.node_tree.links.new(ramp.outputs["Color"], p.inputs["Base Color"])
    return m


def palette() -> Mats:
    data = {
        "stone": ((0.43, 0.374, 0.278), 0.28, 0),
        "cap": ((0.59, 0.537, 0.429), 0.18, 0),
        "yard": ((0.229, 0.244, 0.199), 0.38, 0),
        "ground": ((0.131, 0.156, 0.127), 0.39, 0),
        "wood": ((0.271, 0.143, 0.069), 0.45, 0),
        "black": ((0.012, 0.027, 0.024), 0, 0),
        "cream": ((0.9, 0.813, 0.63), 0, 0),
        "metal": ((0.486, 0.563, 0.512), 0.15, 0.31),
        "seal": ((0.085, 0.123, 0.101), 0.19, 0),
        "brass": ((0.563, 0.301, 0.077), 0.18, 0.32),
        "datum": ((0.559, 0.22, 0.052), 0, 0),
        "tip": ((0.96, 0.324, 0.026), 0, 0.08),
        "trough": ((0.099, 0.212, 0.178), 0.24, 0.19),
        "source": ((0.24, 0.338, 0.263), 0.24, 0.18),
        "liquid": ((0.062, 0.328, 0.375), 0.08, 0),
        "liquid_edge": ((0.68, 0.88, 0.72), 0, 0),
        "reservoir": ((0.073, 0.145, 0.123), 0.12, 0),
        "J": ((0.57, 0.332, 0.091), 0.27, 0),
        "K": ((0.169, 0.338, 0.206), 0.23, 0),
        "L": ((0.340, 0.215, 0.28), 0.28, 0),
        "R": ((0.43, 0.108, 0.053), 0.25, 0),
        "B": ((0.096, 0.251, 0.447), 0.20, 0),
    }
    return {name: material(name, *values) for name, values in data.items()}


def box(name: str, a: P3, b: P3, m: Material, bevel: float = 0.015) -> Object:
    point = tuple((x + y) / 2 for x, y in zip(a, b, strict=True))
    sides = tuple(q - p for p, q in zip(a, b, strict=True))
    return cube(name, point, sides, m, bevel)


def mesh(
    name: str,
    points: Sequence[Sequence[float]],
    faces: list[tuple[int, ...]],
    m: Material,
) -> Object:
    shape = bpy.data.meshes.new(name)
    shape.from_pydata(points, [], faces)
    shape.update()
    obj = bpy.data.objects.new(name, shape)
    obj.data.materials.append(m)
    bpy.context.collection.objects.link(obj)
    return obj


def line(name: str, points: list[P3], radius: float, mat: Material) -> Object:
    mod = bpy.data.curves.new(name, "CURVE")
    mod.dimensions = "3D"
    mod.resolution_u = 1
    mod.bevel_depth = radius
    mod.bevel_resolution = 3
    spl = mod.splines.new("POLY")
    spl.points.add(len(points) - 1)
    for p, v in zip(points, spl.points, strict=True):
        v.co = (*p, 1)
    ob = bpy.data.objects.new(name, mod)
    ob.data.materials.append(mat)
    bpy.context.collection.objects.link(ob)
    return ob


def pipe(name: str, path: list[P3], rad: float, wall: float, mat: Material) -> Object:
    sides = 22
    normal = Vector((0, 0, 1))
    points = []
    for k, node in enumerate(path):
        before = Vector(path[max(0, k - 1)])
        after = Vector(path[min(k + 1, len(path) - 1)])
        tangent = (after - before).normalized()
        across = tangent.cross(normal).normalized()
        for radius in (rad, rad - wall):
            points.extend(
                Vector(node)
                + radius
                * (cos(tau * j / sides) * normal + sin(tau * j / sides) * across)
                for j in range(sides)
            )
    duo = 2 * sides
    faces = []
    for i in range(len(path) - 1):
        q, r = i * duo, (i + 1) * duo
        for j in range(sides):
            k = (j + 1) % sides
            faces.extend(
                [
                    (q + j, q + k, r + k, r + j),
                    (q + sides + j, r + sides + j, r + sides + k, q + sides + k),
                ]
            )
    for i in (0, (len(path) - 1) * duo):
        faces.extend(
            (i + j, i + sides + j, i + sides + (j + 1) % sides, i + (j + 1) % sides)
            for j in range(sides)
        )
    return mesh(name, points, faces, mat)


def text(
    name: str,
    caption: str,
    p: P3,
    height: float,
    m: Material,
    vertical: bool = False,
    rotated: bool = False,
) -> None:
    mod = bpy.data.curves.new(name, "FONT")
    mod.body, mod.size = caption, height
    mod.align_x, mod.align_y = "CENTER", "CENTER"
    obj = bpy.data.objects.new(name, mod)
    obj.location = p
    obj.rotation_euler = (pi / 2 if vertical else 0, 0, pi if rotated else 0)
    obj.data.materials.append(m)
    bpy.context.collection.objects.link(obj)


def plate(
    s: str,
    p: P3,
    m: Mats,
    reverse: bool = False,
    tint: str = "black",
    size: float = 0.29,
) -> None:
    x, y, z = p
    w = 0.22 + size * 0.7 * len(s)
    box(
        "Physical enamel or cast location plaque",
        (x - w / 2, y - 0.2, z - 0.02),
        (x + w / 2, y + 0.2, z + 0.024),
        m[tint],
        0.023,
    )
    text(
        "Enamel location mark", s, (x, y, z + 0.027), size, m["cream"], rotated=reverse
    )


def cylinder(
    name: str,
    p: P3,
    radius: float,
    depth: float,
    m: Material,
    orientation: tuple[float, float, float] = (0, 0, 0),
) -> Object:
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=34, radius=radius, depth=depth, location=p, rotation=orientation
    )
    obj = bpy.context.object
    obj.name = name
    obj.data.materials.append(m)
    return obj
