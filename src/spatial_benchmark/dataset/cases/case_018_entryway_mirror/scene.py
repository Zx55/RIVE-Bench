"""Build the entryway architecture, furnishings, and lighting."""

from math import cos, pi, sin, tau
from pathlib import Path

import bpy
from mathutils import Vector

from spatial_benchmark.blender import assets as visual_assets
from spatial_benchmark.blender import geometry as g
from spatial_benchmark.blender.materials import wood_material
from spatial_benchmark.blender.objects import area, cube, cylinder
from spatial_benchmark.dataset.cases.case_018_entryway_mirror import (
    assets as furnishings_spec,
)
from spatial_benchmark.dataset.cases.case_018_entryway_mirror import layout as w


def surface(name: str, rgb: tuple[float, float, float]) -> bpy.types.Material:
    return g.material(name, rgb, shader="diffuse")


def materials(assets: Path) -> dict[str, bpy.types.Material]:
    result = {
        "wall": surface("Warm white plaster", (0.58, 0.53, 0.45)),
        "floor": surface("Limestone floor", (0.43, 0.40, 0.35)),
        "grout": surface("Tile grout", (0.24, 0.22, 0.19)),
        "trim": surface("Ivory enamel", (0.69, 0.65, 0.55)),
        "oak": wood_material(),
        "cabinet": surface("Sage cabinet", (0.23, 0.28, 0.22)),
        "bronze": surface("Aged bronze", (0.12, 0.074, 0.035)),
        "dark": surface("Dark linen", (0.077, 0.087, 0.081)),
        "red": surface("Brown leather", (0.29, 0.10, 0.055)),
        "laced": surface("Cream leather", (0.62, 0.53, 0.38)),
        "denim": surface("Blue rug", (0.066, 0.117, 0.144)),
        "border": surface("Faded rust", (0.22, 0.099, 0.065)),
        "straw": surface("Woven jute", (0.29, 0.18, 0.078)),
        "stripe": surface("Oatmeal yarn", (0.57, 0.41, 0.24)),
        "yellow": surface("Ochre umbrella fabric", (0.78, 0.44, 0.019)),
        "shaft": surface("Black handle", (0.027, 0.025, 0.020)),
    }
    visual_assets.apply_finishes(assets, result, furnishings_spec.SURFACES)
    return result


def between(
    name: str,
    start: tuple[float, float, float],
    end: tuple[float, float, float],
    radius: float,
    material: bpy.types.Material,
) -> bpy.types.Object:
    a, b = Vector(start), Vector(end)
    direction = b - a
    part = cylinder(name, tuple((a + b) / 2), radius, direction.length, material)
    part.rotation_euler = direction.to_track_quat("Z", "Y").to_euler()
    return part


def architecture(m: dict[str, bpy.types.Material]) -> list[bpy.types.Object]:
    cube("Floor foundation", (0, 0.73, -0.088), (5.54, 7.32, 0.12), m["grout"], 0)
    tile_size = w.TILES.spacing - w.TILES.gap
    for x, y in w.TILES.centres():
        cube(
            "Honed limestone tile",
            (x, y, -0.024),
            (tile_size, tile_size, 0.046),
            m["floor"],
            0,
        )

    envelope = [
        cube("Ceiling", (0, 0.74, 2.64), (5.54, 7.30, 0.16), m["trim"], 0),
        cube("East wall", (2.48, 0.74, 1.28), (0.14, 7.32, 2.56), m["wall"], 0),
        cube("Landing wall", (0, -2.92, 1.28), (5.02, 0.14, 2.56), m["wall"], 0),
    ]
    cube("West wall", (-2.31, 0.74, 1.28), (0.14, 7.32, 2.56), m["wall"], 0)
    cube("Rear wall", (0.08, 4.39, 1.28), (4.76, 0.14, 2.56), m["wall"], 0)
    for x in (-2.23, 2.40):
        cube("Side skirting", (x, 0.73, 0.055), (0.037, 7.12, 0.11), m["trim"], 0.005)
    cube("Rear skirting", (0.10, 4.29, 0.055), (4.62, 0.04, 0.11), m["trim"], 0.005)

    for left, right in w.DOOR.side_wall_spans((-2.24, 2.41)):
        cube(
            "Doorway wall",
            ((left + right) / 2, 0, 1.28),
            (right - left, 0.20, 2.56),
            m["wall"],
            0,
        )
    for edge in w.DOOR.jamb_centres:
        cube(
            "Door jamb",
            (edge, 0, 1.09),
            (w.DOOR.jamb_width, w.DOOR.depth[1] - w.DOOR.depth[0], 2.18),
            m["trim"],
            0.005,
        )
        for y in (-0.126, 0.126):
            cube("Door casing", (edge, y, 1.10), (0.13, 0.04, 2.20), m["trim"], 0.008)
    cube("Door header", (0.01, 0, w.DOOR.top + 0.20), (1.10, 0.204, 0.40), m["wall"], 0)
    for y in (-0.126, 0.126):
        cube("Head casing", (0.01, y, 2.19), (1.18, 0.045, 0.10), m["trim"], 0.007)
    cube("Oak threshold", (0.01, 0, 0.008), (1.0, 0.24, 0.022), m["oak"], 0.004)
    cube(
        "Open paneled door",
        (0.588, 0.526, 1.045),
        (0.044, 0.90, 2.055),
        m["trim"],
        0.009,
    )
    for z in (0.52, 1.53):
        cube(
            "Door inset panel", (0.611, 0.52, z), (0.010, 0.68, 0.75), m["wall"], 0.014
        )
    between("Door handle", (0.55, 0.875, 1.03), (0.49, 0.875, 1.03), 0.021, m["bronze"])
    return envelope


def furnishings(m: dict[str, bpy.types.Material], assets: Path) -> bpy.types.Object:
    cube(
        "Full-length mirror frame",
        (-2.233, 3.42, 1.14),
        (0.06, 1.30, 2.16),
        m["oak"],
        0.021,
    )
    bpy.ops.mesh.primitive_plane_add(
        size=1, location=(w.MIRROR_X, 3.42, 1.14), rotation=(0, pi / 2, 0)
    )
    mirror = bpy.context.object
    mirror.name = "Full-length mirror glass"
    mirror.scale = (2.08, 1.23, 1.0)
    mirror.data.materials.append(
        g.material("Silvered glass", (0.91, 0.90, 0.86), shader="mirror")
    )

    cube("Oak shoe bench seat", w.BENCH_SEAT.center, w.BENCH_SEAT.size, m["oak"], 0.024)
    bench_x, bench_y, _ = w.BENCH_SEAT.center
    for offset in (-1.20, 0.0, 1.20):
        cube(
            "Bench support",
            (bench_x + offset, bench_y, 0.236),
            (0.07, 0.53, 0.47),
            m["oak"],
            0.010,
        )
    for y in (3.76, 3.86, 3.96, 4.06, 4.16):
        cube(
            "Slatted shoe shelf",
            (bench_x, y, 0.126),
            (2.43, 0.064, 0.04),
            m["oak"],
            0.008,
        )

    for x, y, finish in (
        (-0.96, 3.83, "red"),
        (-0.72, 3.85, "red"),
        (0.18, 4.01, "laced"),
        (0.42, 4.02, "laced"),
    ):
        for level, dimensions in (
            (0.165, (0.16, 0.33, 0.053)),
            (0.205, (0.14, 0.25, 0.10)),
        ):
            shoe = cube("Shoe", (x, y, level), dimensions, m[finish], 0.032)
            shoe.rotation_euler.z = 0.12

    cube(
        "Charcoal seat cushion",
        (-0.75, 3.945, 0.573),
        (0.91, 0.43, 0.096),
        m["dark"],
        0.045,
    )
    visual_assets.place_furnishing(assets, furnishings_spec.BENCH_PLANT)
    cube("Coat rail", (0, 4.29, 1.931), (2.61, 0.052, 0.14), m["oak"], 0.012)
    for x in (-1.13, -0.38, 0.38, 1.13):
        between("Bronze peg", (x, 4.25, 1.94), (x, 4.145, 1.94), 0.021, m["bronze"])

    cube(
        "Tall shoe cabinet",
        (2.065, 2.58, 1.045),
        (0.66, 1.34, 2.03),
        m["cabinet"],
        0.031,
    )
    for y in (2.259, 2.905):
        cube(
            "Recessed cabinet front",
            (1.715, y, 1.13),
            (0.070, 0.61, 1.79),
            m["cabinet"],
            0.035,
        )
        cube(
            "Cabinet inset", (1.675, y, 1.13), (0.019, 0.51, 1.63), m["cabinet"], 0.015
        )
        pull_y = 2.50 if y < 2.60 else 2.67
        between(
            "Cabinet pull",
            (1.64, pull_y, 1.02),
            (1.64, pull_y, 1.25),
            0.014,
            m["bronze"],
        )
    visual_assets.place_furnishing(assets, furnishings_spec.LANDING_TABLE)

    runner_x, runner_y, _ = w.HALL_RUNNER.center
    cube(
        "Woven hall runner",
        w.HALL_RUNNER.center,
        w.HALL_RUNNER.size,
        m["border"],
        0.018,
    )
    cube(
        "Blue runner field",
        (runner_x, runner_y, 0.020),
        (0.73, 1.93, 0.006),
        m["denim"],
        0.012,
    )
    for dy in (-0.86, -0.78, 0.78, 0.86):
        cube(
            "Runner band",
            (runner_x, runner_y + dy, 0.024),
            (0.71, 0.019, 0.004),
            m["stripe"],
            0.003,
        )

    mx, my = w.MAT
    cube("Striped doormat", (mx, my, 0.012), (0.87, 0.51, 0.022), m["straw"], 0.035)
    for dy in (-0.200, -0.13, 0.015, 0.123, 0.191):
        cube(
            "Doormat woven band",
            (mx, my + dy, 0.025),
            (0.80, 0.023, 0.007),
            m["stripe"],
            0.006,
        )
    return mirror


def umbrella(m: dict[str, bpy.types.Material]) -> bpy.types.Object:
    root = bpy.data.objects.new("Folded yellow umbrella", None)
    bpy.context.scene.collection.objects.link(root)
    bpy.ops.mesh.primitive_cone_add(
        vertices=12,
        radius1=0.014,
        radius2=0.057,
        depth=0.43,
        location=(0, 0, -0.105),
    )
    fabric = bpy.context.object
    fabric.name = "Umbrella folds"
    fabric.data.materials.append(m["yellow"])
    parts = [
        fabric,
        cylinder("Fastening strap", (0, 0, 0.006), 0.052, 0.037, m["yellow"]),
    ]
    parts.append(
        between("Umbrella shaft", (0, 0, 0.087), (0, 0, 0.178), 0.013, m["shaft"])
    )
    points = [
        (0.044 - 0.044 * cos(tau * index / 30), 0, 0.18 + 0.044 * sin(tau * index / 30))
        for index in range(16)
    ]
    parts.extend(
        between("Curved umbrella handle", a, b, 0.014, m["shaft"])
        for a, b in zip(points, points[1:])
    )
    for part in parts:
        part.parent = root
        part.visible_diffuse = False
        part.visible_shadow = False
    return root


def lighting(scene: bpy.types.Scene) -> None:
    scene.world.use_nodes = True
    scene.world.node_tree.nodes.get("Background").inputs[
        "Strength"
    ].default_value = 0.30
    for position, size, power in (
        ((0.3, 2.06, 2.48), 1.8, 170),
        ((-0.47, -1.26, 2.44), 1.55, 135),
        ((-0.46, 3.94, 2.48), 1.0, 62),
    ):
        fixture = area(position, size, power)
        fixture.data.color = (1.0, 0.89, 0.74)
