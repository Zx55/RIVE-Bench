"""Background objects and fixed work-site lighting."""

from collections.abc import Mapping
from math import cos, pi, sin
from random import Random

import bpy
from bpy.types import Material, Scene

from spatial_benchmark.blender.objects import area, cube, cylinder
from spatial_benchmark.dataset.cases.case_033_potting_stand.fixtures import TOP_Z


def paving(mat: Mapping[str, Material]) -> None:
    for ix in range(-2, 3):
        for iy in range(-2, 3):
            offset = 0.16 if iy % 2 else 0
            cube(
                "Worn greenhouse paving",
                (ix * 0.32 + offset, iy * 0.27, -0.032),
                (0.316, 0.265, 0.063),
                mat["stone"],
                0.003,
            )


def foliage(x: float, y: float, z: float, mat: Mapping[str, Material]) -> None:
    rng = Random(113)
    for i in range(14):
        angle = i * 2.4
        vx, vy = cos(angle), sin(angle)
        length = rng.uniform(0.08, 0.17)
        width = rng.uniform(0.023, 0.048)
        stalk = z + rng.uniform(0, 0.13)
        root = (x + 0.02 * vx, y + 0.02 * vy, stalk - 0.055)
        center = (x + 0.56 * length * vx, y + 0.56 * length * vy, stalk)
        tip = (x + length * vx, y + length * vy, stalk - 0.023)
        shoulders = [
            (
                center[0] - side * width * vy,
                center[1] + side * width * vx,
                center[2] - 0.014,
            )
            for side in (-1, 1)
        ]
        mesh = bpy.data.meshes.new("Climbing leaf")
        mesh.from_pydata(
            [root, shoulders[0], center, shoulders[1], tip],
            [],
            [(0, 1, 2), (0, 2, 3), (2, 1, 4), (2, 4, 3)],
        )
        mesh.update()
        leaf = bpy.data.objects.new("Foliage outside potting table", mesh)
        bpy.context.collection.objects.link(leaf)
        leaf.data.materials.append(mat["leaf_dark" if i % 2 else "leaf_light"])


def dress_table(mat: Mapping[str, Material]) -> list[str]:
    handle = cylinder(
        "Trowel grip", (-0.688, -0.20, TOP_Z + 0.015), 0.012, 0.132, mat["dark_wood"]
    )
    handle.rotation_euler.x = pi / 2
    blade = cube(
        "Rounded trowel blade",
        (-0.688, -0.324, TOP_Z + 0.007),
        (0.047, 0.106, 0.010),
        mat["steel"],
        0.004,
    )
    blade.rotation_euler.z = 0.055
    cube(
        "Folded linen cloth",
        (0.668, 0.187, TOP_Z + 0.012),
        (0.188, 0.112, 0.024),
        mat["cloth"],
        0.011,
    ).rotation_euler.z = -0.23
    for i in range(4):
        cube(
            "Folded cloth seam",
            (0.677, 0.149 + i * 0.023, TOP_Z + 0.025),
            (0.122, 0.003, 0.001),
            mat["pale_wood"],
            0.0002,
        ).rotation_euler.z = -0.23
    foliage(-0.865, 0.344, TOP_Z - 0.05, mat)
    return ["trowel", "folded cloth", "edge foliage"]


def dress_mat(mat: Mapping[str, Material]) -> list[str]:
    for i in range(2):
        packet = cube(
            "Plain paper seed packet",
            (0.431, 0.244 + i * 0.061, 0.058 + i * 0.005),
            (0.080, 0.105, 0.004),
            mat["paper"],
            0.001,
        )
        packet.rotation_euler.z = -0.12 - i * 0.26
    handle = cube(
        "Wooden nail brush",
        (-0.439, -0.244, 0.062),
        (0.073, 0.111, 0.024),
        mat["pale_wood"],
        0.01,
    )
    handle.rotation_euler.z = -0.08
    return ["paper seed packets", "nail brush"]


def daylight(scene: Scene) -> None:
    scene.world.use_nodes = True
    node = scene.world.node_tree.nodes.get("Background")
    node.inputs["Color"].default_value = (0.74, 0.82, 0.88, 1)
    node.inputs["Strength"].default_value = 0.34
    area((-0.72, 0.54, 3.0), 2.2, 235)
    area((0.90, -0.46, 2.38), 1.74, 112)
