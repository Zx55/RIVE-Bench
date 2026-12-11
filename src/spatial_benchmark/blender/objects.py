"""Shared Blender object primitives and lighting."""

import bpy

from spatial_benchmark.blender import geometry as g


def cube(
    name: str,
    xyz: tuple[float, float, float],
    scale: tuple[float, float, float],
    material: bpy.types.Material,
    bevel: float = 0.015,
) -> bpy.types.Object:
    obj = g.block(name, xyz, scale, material)
    if bevel:
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        modifier = obj.modifiers.new("Rounded edges", "BEVEL")
        modifier.width = bevel
        modifier.segments = 3
        obj.modifiers.new("Weighted normals", "WEIGHTED_NORMAL")
    return obj


def cylinder(
    name: str,
    xyz: tuple[float, float, float],
    radius: float,
    depth: float,
    material: bpy.types.Material,
) -> bpy.types.Object:
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=40, radius=radius, depth=depth, location=xyz
    )
    obj = bpy.context.object
    obj.name = name
    obj.data.materials.append(material)
    return obj


def area(
    xyz: tuple[float, float, float], size: float, energy: float
) -> bpy.types.Object:
    bpy.ops.object.light_add(type="AREA", location=xyz)
    light = bpy.context.object
    light.data.size = size
    light.data.energy = energy
    return light
