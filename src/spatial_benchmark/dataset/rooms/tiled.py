"""Shared tiled indoor scene with neutral materials and lighting."""

from pathlib import Path
from typing import Self

import bpy

from spatial_benchmark.assets.specs import SurfaceFinish
from spatial_benchmark.blender import assets as visual_assets
from spatial_benchmark.blender import geometry as g
from spatial_benchmark.blender.materials import wood_material
from spatial_benchmark.blender.objects import area, cube, cylinder
from spatial_benchmark.dataset.case import INDOOR_PRESETS, INDOOR_TILE_M, Point
from spatial_benchmark.dataset.layouts.indoor import TileGrid

TILES = TileGrid(INDOOR_TILE_M, range(-8, 8), range(-9, 7), 0.003)
SURFACES = (
    SurfaceFinish("wall", "white_plaster_02", 1.55, 0.34),
    SurfaceFinish("floor", "concrete_floor_02", 1.78, 0.36),
)


class Room:
    def __init__(self: Self, stage: str, assets: Path | None) -> None:
        self.scene = g.scene()
        self.realistic = stage != "prototype"
        preset = INDOOR_PRESETS[stage]
        self.dressed = preset.background_clutter
        self.assets = assets
        g.configure_render(
            self.scene, preset.width, preset.height, preset.threads, preset.samples
        )

        colors = {
            "wall": (0.56, 0.53, 0.46),
            "floor": (0.39, 0.36, 0.32),
            "grout": (0.18, 0.17, 0.15),
            "oak": (0.38, 0.22, 0.10),
            "ivory": (0.67, 0.64, 0.55),
            "slate": (0.061, 0.076, 0.086),
            "blue": (0.038, 0.19, 0.34),
            "sage": (0.20, 0.29, 0.22),
            "rust": (0.48, 0.109, 0.05),
            "mustard": (0.70, 0.40, 0.07),
            "linen": (0.37, 0.25, 0.14),
            "steel": (0.29, 0.31, 0.32),
        }
        self.m = {
            name: g.material(name, color, shader="diffuse")
            for name, color in colors.items()
        }
        if assets and self.realistic:
            self.m["oak"] = wood_material()
            visual_assets.apply_finishes(assets, self.m, SURFACES)

        self.scene.world.use_nodes = True
        background = self.scene.world.node_tree.nodes.get("Background")
        background.inputs["Color"].default_value = (0.77, 0.80, 0.86, 1)
        background.inputs["Strength"].default_value = 0.22
        light = area((-1.34, -1.10, 2.88), 1.65, 185)
        light.data.color = (1.0, 0.91, 0.81)
        area((1.40, 0.75, 2.64), 1.40, 102)
        area((1.2, -2.25, 1.95), 1.30, 45)
        self.box("Grout bed", (0, -0.50, -0.048), (6.72, 7.08, 0.09), "grout", 0)
        # Square floor joints give separate RGB views a common scale.
        self.tiles()
        self.box("Back wall", (0, 1.78, 1.52), (6.4, 0.13, 3.04), "wall", 0)
        for x in (-2.97, 2.98):
            self.box("Side wall", (x, -0.32, 1.52), (0.13, 4.29, 3.04), "wall", 0)
            self.box(
                "Skirting",
                (x * 0.977, -0.31, 0.048),
                (0.032, 4.20, 0.096),
                "ivory",
                0.006,
            )
        self.box(
            "Back skirting", (0, 1.695, 0.047), (5.84, 0.034, 0.094), "ivory", 0.006
        )
        if self.realistic:
            self.box("Ceiling", (0, -0.56, 3.04), (6.09, 4.65, 0.15), "ivory", 0)

    def tiles(self: Self) -> None:
        verts = []
        faces = []
        size = TILES.spacing - TILES.gap
        for x, y in TILES.origins():
            idx = len(verts)
            verts.extend(
                (
                    (x, y, -0.001),
                    (x + size, y, -0.001),
                    (x + size, y + size, -0.001),
                    (x, y + size, -0.001),
                )
            )
            faces.append(tuple(range(idx, idx + 4)))
        mesh = bpy.data.meshes.new("Square tile faces")
        mesh.from_pydata(verts, [], faces)
        obj = bpy.data.objects.new("Tiled floor", mesh)
        self.scene.collection.objects.link(obj)
        obj.data.materials.append(self.m["floor"])

    def box(
        self, name: str, xyz: Point, size: Point, color: str, bevel: float = 0.009
    ) -> bpy.types.Object:
        return cube(name, xyz, size, self.m[color], bevel if self.realistic else 0)

    def round(
        self, name: str, xyz: Point, radius: float, depth: float, color: str
    ) -> bpy.types.Object:
        obj = cylinder(name, xyz, radius, depth, self.m[color])
        if self.realistic:
            for face in obj.data.polygons:
                face.use_smooth = len(face.vertices) <= 4
        return obj

    def cable(
        self, name: str, points: tuple[Point, ...], color: str, radius: float = 0.009
    ) -> bpy.types.Object:
        path = bpy.data.curves.new(name, "CURVE")
        path.dimensions = "3D"
        path.resolution_u = 12
        path.bevel_depth = radius
        path.bevel_resolution = 3
        spline = path.splines.new("BEZIER")
        spline.bezier_points.add(len(points) - 1)
        for handle, point in zip(spline.bezier_points, points, strict=True):
            handle.co = point
            handle.handle_left_type = handle.handle_right_type = "AUTO"
        obj = bpy.data.objects.new(name, path)
        self.scene.collection.objects.link(obj)
        path.materials.append(self.m[color])
        return obj


def uncertain_object(obj: bpy.types.Object) -> None:
    """Avoid appearance-only leakage from a hidden intervention in paired renders."""
    obj.visible_shadow = False
    obj.visible_diffuse = False
    obj.visible_glossy = False
