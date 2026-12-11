"""Milled bronze and stone meshes shared by the three arcade photographs."""

from math import cos, pi, sin
from random import Random

import bpy

from spatial_benchmark.blender import geometry as g
from spatial_benchmark.blender.objects import cube, cylinder
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.cases.case_016_arcade_tile.layout import (
    BENCH_CENTER,
    BOARD_HALF_MM,
    COLOR_RGB,
    FRAME_HALF_MM,
    FRAME_MARKS,
    GEOMETRY,
    LETTERS,
)

XY = tuple[float, float]
XYZ = tuple[float, float, float]
Box = tuple[float, float, float, float]
RGB = tuple[float, float, float]
Obj = bpy.types.Object
Mat = bpy.types.Material
BENCH_Z = 0.887


def meter(p: tuple[int, int] | list[int]) -> XY:
    return p[0] / 1000, p[1] / 1000


def offset(p: XY, by: XY) -> XY:
    return p[0] + by[0], p[1] + by[1]


def material(name: str, rgb: RGB, rough: bool, grain: float = 95) -> Mat:
    result = g.material(name, rgb, shader="diffuse")
    if not rough:
        return result

    tree = result.node_tree
    nodes = tree.nodes
    noise = nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = grain
    noise.inputs["Detail"].default_value = 1.8
    place = nodes.new("ShaderNodeNewGeometry")
    tree.links.new(place.outputs["Position"], noise.inputs["Vector"])
    ramp = nodes.new("ShaderNodeValToRGB")
    for stop, scale in zip(ramp.color_ramp.elements, (0.83, 1.14), strict=True):
        stop.color = (*(c * scale for c in rgb), 1)
    tree.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    tree.links.new(ramp.outputs["Color"], nodes.get("Diffuse BSDF").inputs["Color"])
    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.21
    bump.inputs["Distance"].default_value = 0.0013
    tree.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    tree.links.new(bump.outputs["Normal"], nodes.get("Diffuse BSDF").inputs["Normal"])
    return result


def prism(
    name: str, outline: tuple[XY, ...], lo: float, hi: float, surface: Mat
) -> Obj:
    size = len(outline)
    vertices = [(x, y, z) for z in (lo, hi) for x, y in outline]
    faces = [tuple(reversed(range(size))), tuple(range(size, 2 * size))]
    for i in range(size):
        after = (i + 1) % size
        faces.append((i, after, size + after, size + i))
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(surface)
    return obj


def rounded(obj: Obj, radius: float) -> None:
    modifier = obj.modifiers.new("Worked edge", "BEVEL")
    modifier.width = radius
    modifier.segments = 3
    obj.modifiers.new("Corner normals", "WEIGHTED_NORMAL")


def subtract(obj: Obj, cutter: Obj) -> None:
    bpy.context.view_layer.objects.active = obj
    modifier = obj.modifiers.new("Machined recess", "BOOLEAN")
    modifier.operation = "DIFFERENCE"
    modifier.solver = "EXACT"
    modifier.object = cutter
    bpy.ops.object.modifier_apply(modifier=modifier.name)
    bpy.data.objects.remove(cutter, do_unlink=True)


def footprint(axis: str, half: int, tip: int, width: int) -> tuple[XY, ...]:
    points = (
        (-half, -half),
        (half, -half),
        (half, -width),
        (tip, -width),
        (tip, width),
        (half, width),
        (half, half),
        (-half, half),
        (-half, width),
        (-tip, width),
        (-tip, -width),
        (-half, -width),
    )
    if axis == "ns":
        points = tuple((-y, x) for x, y in points)
    return tuple(meter(p) for p in points)


def level_box(
    name: str, box: Box, z: float, thick: float, mat: Mat, bevel: float
) -> Obj:
    x0, y0, x1, y1 = box
    return cube(
        name,
        ((x0 + x1) / 2, (y0 + y1) / 2, z - thick / 2),
        (x1 - x0, y1 - y0, thick),
        mat,
        bevel,
    )


def detached_tile(world: Record, mat: dict[str, Mat]) -> Obj:
    points = footprint(
        world["tile_axis"],
        GEOMETRY["plate_half_width"],
        GEOMETRY["ear_tip"],
        GEOMETRY["ear_half_width"],
    )
    tile = prism(
        "Single solid bronze tile",
        tuple(offset(p, BENCH_CENTER) for p in points),
        BENCH_Z,
        BENCH_Z + 0.019,
        mat["bronze"],
    )
    for bore in world["holes"]:
        x, y = offset(meter(bore), BENCH_CENTER)
        cutter = cylinder(
            "Bore tool",
            (x, y, BENCH_Z + 0.009),
            GEOMETRY["hole_radius"] / 1000,
            0.080,
            mat["bronze"],
        )
        subtract(tile, cutter)
    rounded(tile, 0.003)

    arrow = (
        (-101, -17),
        (59, -17),
        (59, -54),
        (171, 0),
        (59, 54),
        (59, 17),
        (-101, 17),
    )
    prism(
        "Actual arrow in the bronze face",
        tuple(offset(meter(p), BENCH_CENTER) for p in arrow),
        BENCH_Z + 0.0191,
        BENCH_Z + 0.0197,
        mat["arrow"],
    )
    x, y = BENCH_CENTER
    level_box(
        "Packing foam",
        (x - 0.59, y - 0.43, x + 0.59, y + 0.43),
        BENCH_Z - 0.001,
        0.044,
        mat["foam"],
        0.017,
    )
    level_box(
        "Conservation trestle top",
        (x - 0.82, y - 0.52, x + 0.82, y + 0.52),
        BENCH_Z - 0.046,
        0.071,
        mat["wood"],
        0.027,
    )
    for i in (-1, 1):
        for j in (-1, 1):
            cube(
                "Trestle leg",
                (x + i * 0.69, y + j * 0.37, 0.386),
                (0.090, 0.090, 0.76),
                mat["wood"],
                0.010,
            )
    return tile


def annulus(
    name: str, outer: float, inner: float, z: float, thick: float, mat: Mat
) -> Obj:
    count = 56
    ring = tuple(
        (cos(i * 2 * pi / count), sin(i * 2 * pi / count)) for i in range(count)
    )
    vertices = [
        (r * x, r * y, level)
        for level in (z - thick, z)
        for r in (outer, inner)
        for x, y in ring
    ]
    faces = []
    for i in range(count):
        j = (i + 1) % count
        faces.extend(
            (
                (i, count + i, count + j, j),
                (2 * count + i, 2 * count + j, 3 * count + j, 3 * count + i),
                (i, j, 2 * count + j, 2 * count + i),
                (count + i, 3 * count + i, 3 * count + j, count + j),
            )
        )
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(mat)
    return obj


def recess(world: Record, mat: dict[str, Mat]) -> list[Obj]:
    fixed = FRAME_HALF_MM / 1000
    frame = level_box(
        "Permanent limestone facing ring",
        (-fixed, -fixed, fixed, fixed),
        0.005,
        0.104,
        mat["frame"],
        0,
    )
    cutter = cube(
        "Inner recess tooling", (0, 0, 0), (0.669, 0.669, 0.31), mat["frame"], 0
    )
    subtract(frame, cutter)
    rounded(frame, 0.002)

    insert = level_box(
        "Stone inner mounting slab",
        (-0.336, -0.336, 0.336, 0.336),
        0.003,
        0.100,
        mat["seat"],
        0,
    )
    opening = footprint(
        world["pocket_axis"],
        GEOMETRY["recess_half_width"],
        GEOMETRY["pocket_tip"],
        GEOMETRY["pocket_half_width"],
    )
    subtract(
        insert,
        prism("Matching well and pockets tooling", opening, -0.15, 0.13, mat["seat"]),
    )
    rounded(insert, 0.002)
    level_box(
        "Sunken well floor", (-0.33, -0.33, 0.33, 0.33), -0.020, 0.012, mat["well"], 0
    )

    x, y = meter(world["post"])
    post = cylinder(
        "Seat locating post",
        (x, y, -0.002),
        GEOMETRY["post_radius"] / 1000,
        0.036,
        mat["bronze"],
    )
    rounded(post, 0.002)
    tri = tuple(meter(p) for p in ((-396, 372), (-362, 351), (-366, 392)))
    prism("Single triangular brass inlay", tri, 0.004, 0.006, mat["triangle"])
    for index in (1, 2):
        x, y = meter(FRAME_MARKS[f"dot_{index}"])
        cylinder(f"Pale round inlay {index}", (x, y, 0.006), 0.010, 0.003, mat["ivory"])

    side = BOARD_HALF_MM / 1000
    cover = level_box(
        "Opaque protection board",
        (-side, -side, side, side),
        0.049,
        0.018,
        mat["board"],
        0.010,
    )
    seal = level_box(
        "Opaque cover skirt",
        (-side + 0.001, -side + 0.001, side - 0.001, side - 0.001),
        0.033,
        0.032,
        mat["foam"],
        0,
    )
    subtract(
        seal,
        cube(
            "Ventless cover hollow", (0, 0, 0.016), (0.651, 0.651, 0.12), mat["foam"], 0
        ),
    )
    grip = annulus("Flush lifting pull ring", 0.042, 0.027, 0.053, 0.006, mat["grip"])
    grip.location = (-0.008, 0.014, 0)
    return [cover, seal, grip]


def region_outside(box: Box, half: float) -> list[Box]:
    x0, y0, x1, y1 = box
    middle_left, middle_right = max(x0, -half), min(x1, half)
    if middle_left >= middle_right or y1 <= -half or y0 >= half:
        return [box]
    possible = [
        (x0, y0, middle_left, y1),
        (middle_right, y0, x1, y1),
        (middle_left, y0, middle_right, min(y1, -half)),
        (middle_left, max(y0, half), middle_right, y1),
    ]
    return [r for r in possible if r[2] - r[0] > 0.006 and r[3] - r[1] > 0.006]


def paving(world: Record, mat: dict[str, Mat]) -> None:
    centers = {
        tuple(m): letter for m, letter in zip(world["markers"], LETTERS, strict=True)
    }
    markers = {meter(p): letter for p, letter in centers.items()}
    spacing = max(abs(c) for p in world["markers"] for c in p) / 3000
    radius = GEOMETRY["marker_radius"] / 1000
    level_box(
        "Sanded paving joints", (-4.5, -2.1, 2.0, 2.1), -0.026, 0.27, mat["joint"], 0
    )
    rng = Random(612)
    for i in range(-15, 7):
        for j in range(-6, 7):
            x, y = i * spacing, j * spacing
            material_index = rng.randrange(4)
            bound = spacing / 2 - 0.0015
            letter = markers.get((round(x, 3), round(y, 3)))
            for box in region_outside(
                (x - bound, y - bound, x + bound, y + bound), 0.414
            ):
                cobble = level_box(
                    "Set limestone paver",
                    box,
                    -0.002,
                    0.042,
                    mat[f"stone_{material_index}"],
                    0,
                )
                if letter is not None:
                    cutter = cylinder(
                        "Ceramic seat tool",
                        (x, y, 0.006),
                        radius + 0.002,
                        0.13,
                        mat["joint"],
                    )
                    subtract(cobble, cutter)
                rounded(cobble, 0.0024)
            if letter is not None:
                disc = cylinder(
                    f"Ceramic disk {letter}", (x, y, -0.004), radius, 0.012, mat[letter]
                )
                rounded(disc, 0.002)


def disk_protectors(world: Record, mat: dict[str, Mat]) -> list[Obj]:
    radius = (GEOMETRY["marker_radius"] + 12) / 1000
    return [
        cylinder(
            "Neutral felt disk protector",
            (*meter(position), 0.005),
            radius,
            0.013,
            mat["foam"],
        )
        for position in world["markers"]
    ]


def palette(dressed: bool) -> dict[str, Mat]:
    colors = {
        "bronze": (0.49, 0.27, 0.080),
        "arrow": (0.014, 0.060, 0.050),
        "foam": (0.069, 0.078, 0.071),
        "wood": (0.25, 0.142, 0.057),
        "frame": (0.43, 0.35, 0.25),
        "seat": (0.32, 0.30, 0.24),
        "well": (0.060, 0.065, 0.065),
        "triangle": (0.57, 0.324, 0.075),
        "ivory": (0.82, 0.77, 0.59),
        "board": (0.069, 0.087, 0.080),
        "grip": (0.19, 0.199, 0.155),
        "joint": (0.20, 0.17, 0.13),
        "stone_0": (0.52, 0.432, 0.317),
        "stone_1": (0.49, 0.415, 0.309),
        "stone_2": (0.45, 0.383, 0.337),
        "stone_3": (0.57, 0.50, 0.36),
        "greenery": (0.067, 0.16, 0.065),
        "rag": (0.32, 0.103, 0.075),
        "tape": (0.52, 0.397, 0.207),
        **COLOR_RGB,
    }
    rough = {
        "bronze",
        "foam",
        "wood",
        "frame",
        "seat",
        "well",
        "board",
        "joint",
        "stone_0",
        "stone_1",
        "stone_2",
        "stone_3",
        "rag",
    }
    return {
        name: material(name, rgb, dressed and name in rough)
        for name, rgb in colors.items()
    }


def clutter(mat: dict[str, Mat]) -> None:
    # Keep the marked disk ring and seating axes clear.
    cube(
        "Stone arcade column foot",
        (0.99, 0.75, 0.044),
        (0.38, 0.42, 0.09),
        mat["frame"],
        0.030,
    )
    cube(
        "Stone arcade column",
        (1.06, 0.81, 0.92),
        (0.215, 0.23, 1.8),
        mat["frame"],
        0.020,
    )
    cube(
        "Exterior planter rim",
        (-0.94, 0.79, 0.10),
        (0.31, 0.32, 0.20),
        mat["seat"],
        0.025,
    )
    rng = Random(351)
    for _ in range(18):
        delta = (rng.uniform(-0.13, 0.13), rng.uniform(-0.12, 0.12))
        center = offset((-0.94, 0.79), delta)
        leaf = cube(
            "Planter leaf",
            (*center, rng.uniform(0.20, 0.35)),
            (0.040, 0.125, 0.015),
            mat["greenery"],
            0.004,
        )
        leaf.rotation_euler = (
            rng.uniform(-0.7, 0.7),
            rng.uniform(-0.7, 0.7),
            rng.uniform(0, pi),
        )
    p = offset(BENCH_CENTER, (0.44, -0.34))
    rag = cube(
        "Folded conservation cloth",
        (*p, BENCH_Z + 0.012),
        (0.17, 0.13, 0.025),
        mat["rag"],
        0.012,
    )
    rag.rotation_euler.z = 0.37
    p = offset(BENCH_CENTER, (-0.43, 0.31))
    spool = annulus(
        "Paper masking tape roll", 0.063, 0.036, BENCH_Z + 0.032, 0.032, mat["tape"]
    )
    spool.location = (*p, 0)
