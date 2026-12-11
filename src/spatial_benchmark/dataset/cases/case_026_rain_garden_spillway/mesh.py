"""Tile-unit placement for solid Blender blocks."""

import bpy

from spatial_benchmark.blender import geometry as g
from spatial_benchmark.dataset.case import Point as Point3
from spatial_benchmark.dataset.cases.case_026_rain_garden_spillway.layout import meters

Object = bpy.types.Object
Material = bpy.types.Material


def box(name: str, at: Point3, size: Point3, material: Material) -> Object:
    return g.block(name, meters(at), meters(size), material)
