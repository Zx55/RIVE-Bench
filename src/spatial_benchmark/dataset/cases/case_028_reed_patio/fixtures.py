"""Opaque patio fixtures, paver labels and planter geometry."""

from math import cos, pi, sin

import bpy
from mathutils import Vector

from spatial_benchmark.blender import geometry as g
from spatial_benchmark.blender.objects import cube, cylinder
from spatial_benchmark.dataset.cases.case_028_reed_patio.layout import (
    BLOOM_Z,
    OPTIONS,
    PAD_ROW,
    ROW,
    SCREEN,
    TILE,
    Patio,
    Point,
    meters,
)

Material = bpy.types.Material
Obj = bpy.types.Object
Palette = dict[str, Material]
Bounds = tuple[Point, Point]


def palette() -> Palette:
    tints = {
        "stucco": (0.67, 0.57, 0.43),
        "rear boards": (0.62, 0.54, 0.42),
        "eave": (0.27, 0.20, 0.13),
        "deck": (0.37, 0.34, 0.29),
        "tile 0": (0.56, 0.52, 0.45),
        "tile 1": (0.58, 0.54, 0.47),
        "tile 2": (0.53, 0.49, 0.42),
        "tile 3": (0.57, 0.51, 0.44),
        "teal strip": (0.048, 0.20, 0.18),
        "rust strip": (0.36, 0.15, 0.060),
        "reed backing": (0.175, 0.075, 0.035),
        "reed slats": (0.236, 0.10, 0.044),
        "reed bright": (0.26, 0.12, 0.049),
        "flange": (0.12, 0.11, 0.095),
        "shelf": (0.38, 0.24, 0.127),
        "clay": (0.40, 0.115, 0.052),
        "soil": (0.12, 0.068, 0.022),
        "stem": (0.087, 0.225, 0.054),
        "leaf": (0.12, 0.31, 0.065),
        "golden petal": (0.66, 0.43, 0.011),
        "lichen": (0.22, 0.28, 0.16),
        "censer": (0.15, 0.21, 0.205),
        "paint blue": (0.16, 0.24, 0.31),
    }
    materials = {
        name: g.material(name, rgb, shader="diffuse") for name, rgb in tints.items()
    }
    for name, tint in {
        "turquoise stud": (0.055, 0.38, 0.345),
        "pad": (0.060, 0.117, 0.122),
        "ink": (0.67, 0.63, 0.53),
        "flower witness": (0.78, 0.525, 0.018),
    }.items():
        materials[name] = g.material(name, tint)
    return materials


def slab(
    name: str, lo: Point, hi: Point, material: Material, bevel_mm: float = 0.0
) -> Obj:
    center = tuple((a + b) / 2 for a, b in zip(lo, hi, strict=True))
    span = tuple(b - a for a, b in zip(lo, hi, strict=True))
    return cube(name, meters(center), meters(span), material, bevel_mm / 1000)


def mass_boxes(name: str, boxes: list[Bounds], color: Material) -> Obj:
    vertices = []
    polygons = []
    for (x, y, z), (right, back, top) in boxes:
        j = len(vertices)
        vertices.extend(
            map(
                meters,
                (
                    (x, y, z),
                    (right, y, z),
                    (right, back, z),
                    (x, back, z),
                    (x, y, top),
                    (right, y, top),
                    (right, back, top),
                    (x, back, top),
                ),
            )
        )
        polygons.extend(
            tuple(j + local for local in face)
            for face in (
                (0, 3, 2, 1),
                (0, 1, 5, 4),
                (1, 2, 6, 5),
                (2, 3, 7, 6),
                (3, 0, 4, 7),
                (4, 5, 6, 7),
            )
        )
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(vertices, [], polygons)
    mesh.update()
    item = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(item)
    item.data.materials.append(color)
    return item


def deck(colors: Palette) -> None:
    slab("Paver underlay", (-5, -8, -0.15), (13, 4.70, -0.016), colors["deck"])
    for shade in range(4):
        boxes = [
            ((x + 0.015, y + 0.015, -0.02), (x + 0.985, min(4.68, y + 0.985), 0))
            for x in range(-5, 13)
            for y in range(-8, 5)
            if (x + 3 * y + x * y) % 4 == shade
        ]
        mass_boxes(f"Unglazed outdoor tiles {shade}", boxes, colors[f"tile {shade}"])
    for x, label in ((0, "teal strip"), (8, "rust strip")):
        slab(label, (x - 0.032, -8, 0.001), (x + 0.032, 4.68, 0.007), colors[label])
    for x in range(9):
        cylinder(
            f"Rear witness stud {x}",
            meters((x, ROW, 0.013)),
            0.077 * TILE,
            0.012 * TILE,
            colors["turquoise stud"],
        )


def architecture(colors: Palette) -> None:
    slab(
        "Townhouse rear wall",
        (-4.35, 4.57, -0.03),
        (12.35, 5.30, 6.32),
        colors["stucco"],
    )
    siding = [
        ((-4.34, 4.53, 0.25 + i * 0.405), (12.34, 4.57, 0.635 + i * 0.405))
        for i in range(15)
    ]
    mass_boxes("Rear wall cedar siding", siding, colors["rear boards"])
    slab(
        "Rear overhang trim", (-4.38, 4.32, 5.98), (12.38, 5.5, 6.26), colors["eave"], 3
    )
    for x in (0.24, 4.14, 7.86):
        slab(
            f"Shelf bracket {x}",
            (x - 0.051, 4.45, 0.97),
            (x + 0.051, 4.58, 1.72),
            colors["flange"],
            3,
        )
    for i in range(4):
        slab(
            f"Wall shelf board {i}",
            (i * 2.025, 3.70, 1.58),
            (i * 2.025 + 1.99, 4.57, 1.72),
            colors["shelf"],
            2,
        )
    for x in (-3.67, 10.65):
        slab(
            "Tall masonry post",
            (x - 0.21, 4.50, 0),
            (x + 0.21, 4.80, 5.93),
            colors["stucco"],
            5,
        )


def screen(colors: Palette) -> None:
    (xmin, xmax), (ymin, ymax), (bottom, top) = SCREEN
    slab(
        "Opaque reed panel",
        (xmin, ymin + 0.02, bottom),
        (xmax, ymax, top),
        colors["reed backing"],
    )
    count = 53
    pitch = (xmax - xmin) / count
    for shade, ink in ((0, "reed slats"), (1, "reed bright")):
        boxes = [
            (
                (xmin + i * pitch + 0.006, ymin, bottom + 0.035),
                (xmin + (i + 1) * pitch - 0.006, ymin + 0.041, top - 0.035),
            )
            for i in range(count)
            if i % 2 == shade
        ]
        mass_boxes(f"Reed texture {ink}", boxes, colors[ink])
    for x in (xmin + 0.014, xmax - 0.014):
        slab(
            "Vertical reed edge",
            (x - 0.014, ymin, bottom),
            (x + 0.014, ymax, top),
            colors["reed backing"],
        )
    for x in (1.70, 5.87):
        slab(
            "Reed panel foot",
            (x - 0.047, 2.00, 0),
            (x + 0.047, 2.075, bottom + 0.08),
            colors["flange"],
            3,
        )
        slab(
            "Reed panel shoe",
            (x - 0.16, 1.98, 0.012),
            (x + 0.16, 2.21, 0.065),
            colors["flange"],
            3,
        )


def letter(name: str, x: float, colors: Palette) -> None:
    text = bpy.data.curves.new(f"Paver {name} letter curves", "FONT")
    text.body = name
    text.align_x = "CENTER"
    text.align_y = "CENTER"
    text.size = TILE * 0.245
    obj = bpy.data.objects.new(f"Letter {name}", text)
    bpy.context.collection.objects.link(obj)
    obj.location = meters((x, PAD_ROW, 0.074))
    obj.data.materials.append(colors["ink"])


def pavers(world: Patio, colors: Palette) -> None:
    for name, value in zip(OPTIONS, world.pads, strict=True):
        x = value / 1000
        slab(
            f"Square {name}",
            (x - 0.275, PAD_ROW - 0.28, 0.016),
            (x + 0.275, PAD_ROW + 0.28, 0.065),
            colors["pad"],
            5,
        )
        letter(name, x, colors)


def sphere(name: str, point: Point, radii: Point, surface: Material) -> Obj:
    bpy.ops.mesh.primitive_uv_sphere_add(
        segments=32, ring_count=16, location=meters(point)
    )
    obj = bpy.context.object
    obj.name = name
    obj.scale = meters(radii)
    obj.data.materials.append(surface)
    for p in obj.data.polygons:
        p.use_smooth = True
    return obj


def stem(name: str, start: Point, end: Point, radius: float, surface: Material) -> Obj:
    a, b = Vector(meters(start)), Vector(meters(end))
    middle = (a + b) / 2
    item = cylinder(name, tuple(middle), TILE * radius, (b - a).length, surface)
    item.rotation_euler = (b - a).to_track_quat("Z", "Y").to_euler()
    return item


def flower(world: Patio, colors: Palette) -> list[Obj]:
    x = world.pot_x / 1000
    bpy.ops.mesh.primitive_cone_add(
        vertices=56,
        radius1=0.145 * TILE,
        radius2=0.223 * TILE,
        depth=0.70 * TILE,
        location=meters((x, ROW, 2.071)),
    )
    pot = bpy.context.object
    pot.name = "Witness terracotta pot"
    pot.data.materials.append(colors["clay"])
    objects = [
        pot,
        cylinder(
            "Witness clay lip",
            meters((x, ROW, 2.413)),
            0.227 * TILE,
            0.075 * TILE,
            colors["clay"],
        ),
        cylinder(
            "Witness soil",
            meters((x, ROW, 2.454)),
            0.199 * TILE,
            0.011 * TILE,
            colors["soil"],
        ),
    ]
    focus_x, focus_y = x + world.stem_dx, ROW + world.stem_dy
    objects.append(
        stem(
            "Witness lower stem", (x, ROW, 2.45), (x, ROW, 2.89), 0.019, colors["stem"]
        )
    )
    objects.append(
        stem(
            "Witness upper stem",
            (x, ROW, 2.87),
            (focus_x, focus_y, BLOOM_Z),
            0.014,
            colors["stem"],
        )
    )
    for lane, z, spin in ((-0.10, 2.66, -29), (0.11, 2.81, 26), (-0.085, 2.92, -33)):
        leaf = sphere(
            "Witness leaf", (x + lane, ROW, z), (0.138, 0.047, 0.025), colors["leaf"]
        )
        leaf.rotation_euler.y = spin * pi / 180
        objects.append(leaf)
    for i in range(11):
        angle = i * 2 * pi / 11
        petal = sphere(
            "Witness petal",
            (
                focus_x + 0.151 * cos(angle),
                focus_y - 0.018,
                BLOOM_Z + 0.151 * sin(angle),
            ),
            (0.090, 0.019, 0.060),
            colors["golden petal"],
        )
        petal.rotation_euler.y = -angle
        objects.append(petal)
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=64,
        radius=0.155 * TILE,
        depth=0.032 * TILE,
        location=meters((focus_x, focus_y - 0.007, BLOOM_Z)),
        rotation=(pi / 2, 0, 0),
    )
    marker = bpy.context.object
    marker.name = "Witness flower core"
    marker.data.materials.append(colors["flower witness"])
    objects.append(marker)

    # The moving plant is illuminated and remains opaque to camera rays. Direct shadows and secondary paths are shared by the matching surveys.
    for obj in objects:
        obj.visible_shadow = False
        obj.visible_diffuse = False
        obj.visible_glossy = False
        obj.visible_transmission = False
        obj.visible_volume_scatter = False
    return objects


def clutter(colors: Palette) -> None:
    slab("Door frame", (8.83, 4.465, 0.10), (11.45, 4.53, 5.60), colors["eave"], 5)
    slab(
        "Painted patio door",
        (8.98, 4.435, 0.21),
        (11.31, 4.47, 5.47),
        colors["paint blue"],
        4,
    )
    for z in (1.55, 3.12, 4.43):
        slab(
            "Door inset rail",
            (9.09, 4.403, z - 0.024),
            (11.21, 4.435, z + 0.024),
            colors["eave"],
            3,
        )
    slab("Door pull", (9.18, 4.38, 2.77), (9.36, 4.424, 2.85), colors["flange"], 3)
    slab(
        "Cedar foot tray", (-1.80, 3.86, 0.06), (-0.80, 4.38, 0.16), colors["shelf"], 8
    )
    slab("Timber planter", (9.52, 2.05, 0.04), (10.76, 2.82, 0.54), colors["shelf"], 9)
    for i in range(5):
        sphere(
            "Low garden foliage",
            (9.67 + i * 0.192, 2.42, 0.65),
            (0.19, 0.11, 0.18),
            colors["lichen"],
        )
    for x, y in ((-0.84, -4.19), (8.96, -5.35)):
        cylinder(
            "Outdoor gray cache pot",
            meters((x, y, 0.26)),
            0.25 * TILE,
            0.49 * TILE,
            colors["censer"],
        )
        for i in range(5):
            sphere(
                "Dark rosemary cluster",
                (x + 0.14 * cos(i * 2 * pi / 5), y + 0.14 * sin(i * 2 * pi / 5), 0.58),
                (0.12, 0.12, 0.24),
                colors["lichen"],
            )
