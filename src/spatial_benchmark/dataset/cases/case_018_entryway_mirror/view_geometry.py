"""Export conservative mirror and frustum geometry for the Lean view contracts."""

from math import ceil, floor
from typing import Any

import bpy
from mathutils import Vector

from spatial_benchmark.dataset.cases.case_018_entryway_mirror import case as w

NORMAL_SCALE = 1_000_000
UNIT = 1_000
MARGIN_MM = 2
ROUTE_HEIGHT_MM = (1000, 2200)
OPAQUE_GEOMETRY = {"MESH", "CURVE", "SURFACE", "FONT", "META"}


def bounds(obj: bpy.types.Object, graph: bpy.types.Depsgraph) -> list[list[int]]:
    evaluated = obj.evaluated_get(graph)
    vertices = [evaluated.matrix_world @ Vector(v) for v in evaluated.bound_box]
    return [
        [
            floor(min(point[axis] for point in vertices) * UNIT) - MARGIN_MM,
            ceil(max(point[axis] for point in vertices) * UNIT) + MARGIN_MM,
        ]
        for axis in range(3)
    ]


def frustum(scene: bpy.types.Scene, camera: bpy.types.Object) -> list[dict[str, Any]]:
    rotation = camera.matrix_world.to_quaternion()
    corners = [rotation @ corner for corner in camera.data.view_frame(scene=scene)]
    forward = rotation @ Vector((0, 0, -1))
    origin = [round(value * UNIT) for value in camera.location]
    result = []
    for first, second in zip(corners, corners[1:] + corners[:1], strict=True):
        normal = first.cross(second).normalized()
        if normal.dot(forward) < 0:
            normal = -normal
        inward = [round(value * NORMAL_SCALE) for value in normal]
        offset = sum(a * b for a, b in zip(inward, origin, strict=True))
        result.append({"inward": inward, "offset": offset})
    return result


def export(
    scene: bpy.types.Scene,
    cameras: dict[str, bpy.types.Object],
    target: bpy.types.Object,
    glass: bpy.types.Object,
    points: tuple[Vector, ...],
) -> dict[str, Any]:
    graph = bpy.context.evaluated_depsgraph_get()
    parts = [bounds(child, graph) for child in target.children if child.type == "MESH"]
    target_box = [
        [min(part[axis][0] for part in parts), max(part[axis][1] for part in parts)]
        for axis in range(3)
    ]
    panel_box = bounds(glass, graph)
    panel = [
        [edge[0] + 2 * MARGIN_MM + 1, edge[1] - 2 * MARGIN_MM - 1]
        for edge in panel_box[1:]
    ]
    mirror = cameras[w.VIEWS[0].name]
    terminal = cameras[w.VIEWS[-1].name]
    # The traced legs only occupy this vertical range. Separate all other
    # geometry first, leaving a short exact box-intersection check in Lean.
    lo = floor(min(mirror.location.z, *(point.z for point in points)) * UNIT)
    hi = ceil(max(mirror.location.z, *(point.z for point in points)) * UNIT)
    obstacles = {}
    route_obstacles = {}
    for obj in scene.objects:
        if (
            obj.type != "MESH"
            or obj == glass
            or obj.parent == target
            or obj.hide_render
        ):
            continue
        box = bounds(obj, graph)
        if obj != glass and box[2][0] <= hi and lo <= box[2][1]:
            obstacles[obj.name] = box
        if box[2][0] <= ROUTE_HEIGHT_MM[1] and ROUTE_HEIGHT_MM[0] <= box[2][1]:
            route_obstacles[obj.name] = box

    # The un-beveled wall cube is solid throughout this guarded inner box.
    wall = bounds(scene.objects["Doorway wall"], graph)
    solid_left_wall = [
        [low + 2 * MARGIN_MM + 1, high - 2 * MARGIN_MM - 1] for low, high in wall
    ]

    return {
        "route_obstacles": route_obstacles,
        "route_coverage_z": ROUTE_HEIGHT_MM,
        "solid_left_wall": solid_left_wall,
        "normal_scale": NORMAL_SCALE,
        "plane_guard": MARGIN_MM * NORMAL_SCALE,
        "target_box": target_box,
        "mirror": {
            "eye": [round(value * UNIT) for value in mirror.location],
            "clip": frustum(scene, mirror),
            "panel": panel,
            "obstacles": obstacles,
            "coverage_z": [lo, hi],
            "view": mirror.name,
        },
        "terminal": {"clip": frustum(scene, terminal), "view": terminal.name},
    }
