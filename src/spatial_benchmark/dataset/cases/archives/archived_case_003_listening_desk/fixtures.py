"""Assemble the desk, physical cable paths, and optional background objects."""

from math import radians

import bpy

from spatial_benchmark.blender import geometry as g
from spatial_benchmark.blender.objects import cube, cylinder
from spatial_benchmark.dataset.cases.archives.archived_case_003_listening_desk.layout import (
    BADGES,
    OPTIONS,
    PLUGS,
    PLUG_Z,
    RADIUS,
    Point,
    Wiring,
    badge,
    cable_at,
    meters,
    path_samples,
    port,
)


Object = bpy.types.Object
Material = bpy.types.Material
Palette = dict[str, Material]


def palette(gray: bool) -> Palette:
    muted = {
        "Desk": (0.31, 0.23, 0.17),
        "Back panel": (0.15, 0.24, 0.24),
        "Brushed aluminum": (0.40, 0.36, 0.32),
        "Control body": (0.14, 0.19, 0.21),
        "Outer keys": (0.08, 0.10, 0.10),
        "Black rubber": (0.017, 0.019, 0.021),
        "Mat": (0.57, 0.47, 0.33),
        "Note": (0.68, 0.60, 0.41),
        "Trim": (0.21, 0.26, 0.28),
        "Cloth": (0.23, 0.17, 0.18),
        "Foam": (0.08, 0.09, 0.11),
    }
    references = {
        "Yellow": (0.79, 0.49, 0.018),
        "Teal": (0.020, 0.30, 0.37),
        "Red": (0.59, 0.034, 0.025),
        "Cream": (0.78, 0.64, 0.36),
        "Green": (0.020, 0.31, 0.14),
        "Blue": (0.022, 0.14, 0.57),
        "Ivory": (0.78, 0.71, 0.56),
        "Copper": (0.58, 0.161, 0.038),
        "Print": (0.022, 0.018, 0.013),
    }
    surfaces = {}
    for name, color in muted.items():
        if gray and name in {"Desk", "Back panel", "Mat"}:
            grey = sum(color) / 3
            color = (grey,) * 3
        surfaces[name] = g.material(name, color, shader="diffuse")
    surfaces.update(
        {name: g.material(name, color) for name, color in references.items()}
    )
    return surfaces


def box(
    name: str, center: Point, size: Point, material: Material, bevel: float = 1.0
) -> Object:
    return cube(
        name,
        meters(center),
        tuple(value / 1000 for value in size),
        material,
        bevel=bevel / 1000,
    )


def disk(
    name: str, center: Point, radius: float, height: float, material: Material
) -> Object:
    return cylinder(name, meters(center), radius / 1000, height / 1000, material)


def tube(name: str, points: list[Point], radius: float, material: Material) -> Object:
    path = bpy.data.curves.new(name, "CURVE")
    path.dimensions = "3D"
    path.resolution_u = 1
    path.bevel_depth = radius / 1000
    path.bevel_resolution = 4
    path.use_fill_caps = True
    strand = path.splines.new("POLY")
    strand.points.add(len(points) - 1)
    for joint, point in zip(strand.points, points, strict=True):
        joint.co = (*meters(point), 1)
    cable = bpy.data.objects.new(name, path)
    bpy.context.collection.objects.link(cable)
    cable.data.materials.append(material)
    return cable


def label(
    name: str, text: str, center: Point, size: float, material: Material
) -> Object:
    glyph = bpy.data.curves.new(name, "FONT")
    glyph.body = text
    glyph.align_x = "CENTER"
    glyph.align_y = "CENTER"
    glyph.size = size / 1000
    glyph.extrude = 0.00008
    item = bpy.data.objects.new(name, glyph)
    bpy.context.collection.objects.link(item)
    item.location = meters(center)
    item.rotation_euler.z = radians(90)
    item.data.materials.append(material)
    return item


def furniture(colors: Palette) -> None:
    desk = colors["Desk"]
    frame = colors["Trim"]
    box("Oak listening desk", (510, 0, -18), (1290, 693, 36), desk, 4)
    box(
        "Rear matte low desk screen",
        (510, -342, 140),
        (1290, 22, 280),
        colors["Back panel"],
        3,
    )
    box("Back rail", (510, -329, 18), (1230, 12, 25), frame, 1)
    box("Front edge", (510, 340, -17), (1280, 24, 31), frame, 3)
    box("Woven label mat", (906, 0, 1.7), (207, 458, 3.4), colors["Mat"], 2)
    for side in (-1, 1):
        box("Mat hem", (906, side * 217, 3.9), (198, 2, 0.8), desk, 0.25)


def controls(world: Wiring, colors: Palette) -> None:
    body, rubber = colors["Control body"], colors["Black rubber"]
    for lane, y in enumerate((-92, 92)):
        hue = "Yellow" if lane == world.button_lane else "Teal"
        box(f"Controller case {lane}", (73, y, 17.5), (72, 72, 35), body, 5)
        box(f"Controller facing {lane}", (73, y, 35), (51, 53, 4), colors["Trim"], 1)
        disk(f"Button bezel {lane}", (73, y, 37.5), 19, 4, colors["Outer keys"])
        disk(f"{hue} button witness", (73, y, 41), 14.5, 5, colors[hue])
        tube(
            f"Controller strain relief {lane}",
            [(103, y, 31), (124, y, 31)],
            8.2,
            rubber,
        )
        for dx in (-28, 28):
            disk(
                f"Controller screw {lane}",
                (73 + dx, y + 29, 36),
                1.8,
                1,
                colors["Brushed aluminum"],
            )
    box("Listening instruction card", (159, -218, 1.5), (52, 53, 3), colors["Note"], 1)
    label("Listening instruction title", "LISTEN", (159, -218, 3.1), 8, colors["Print"])


def rear_panel(world: Wiring, colors: Palette) -> None:
    body, rubber = colors["Control body"], colors["Black rubber"]
    for lane, y in enumerate(row[1] for row in PLUGS):
        box(f"Plug housing {lane}", (932, y, 21.5), (45, 42, 39), body, 3)
        tube(
            f"Rear plug strain relief {lane}", [(898, y, 31), (917, y, 31)], 8.1, rubber
        )
        disk(
            f"Ivory plug center {lane}",
            (917, y, PLUG_Z - 0.35),
            4,
            0.7,
            colors["Ivory"],
        )
        for dy in (-16, 16):
            disk(
                f"Plug screw {lane}",
                (944, y + dy, 41.5),
                1.7,
                1,
                colors["Brushed aluminum"],
            )
    for name, (x, y) in zip(OPTIONS, world.dots, strict=True):
        disk(f"Copper marker {name}", (x, y, 4.1), 8.3, 1.4, colors["Copper"])
        label(f"Marker label {name}", name, (x + 15.3, y, 4), 12.1, colors["Print"])


def clip(bank: int, lane: int, colors: Palette) -> None:
    name = BADGES[bank][lane]
    x, y, z = port(bank, lane)
    metal = colors["Brushed aluminum"]
    box(f"{name} holder seat", (x, y + 2, z - 8.1), (14, 68, 5.5), metal, 0.9)
    box(f"{name} badge plate", (x, y + 23, z - 4), (16, 18, 3), metal, 0.8)
    bx, by, bz = badge(bank, lane)
    disk(f"{name} fixed clip badge", (bx, by, bz - 0.25), 5.5, 0.5, colors[name])
    if z > 150:
        anchor = (195, 818)[bank]
        box(
            f"{name} fixed mount arm",
            ((x + anchor) / 2, y - 28, z - 8),
            (abs(x - anchor) + 10, 8, 6),
            metal,
            1,
        )
        box(
            f"{name} fixed mount upright",
            (anchor, y - 28, (z - 8) / 2),
            (13, 12, z - 8),
            metal,
            1,
        )
    else:
        box(f"{name} low riser", (x, y - 27, (z - 8) / 2), (13, 11, z - 8), metal, 1)


def patch_routes(world: Wiring, colors: Palette) -> None:
    for lane in (0, 1):
        tube(
            f"Black lead {lane}",
            path_samples(world, lane),
            RADIUS,
            colors["Black rubber"],
        )
        for bank in (0, 1):
            clip(bank, lane, colors)
    metal = colors["Brushed aluminum"]
    for x in (442, 578):
        for lane in (0, 1):
            _, y, z = cable_at(world, lane, x)
            if z < 70 or not world.crossed:
                box(
                    f"Guide seat {lane} at {x}",
                    (x, y, (z - 5.6) / 2),
                    (9, 16, z - 5.6),
                    metal,
                )
            else:
                anchor = -282
                box(
                    f"Open overpass arm {lane} at {x}",
                    (x, (anchor + y) / 2, z - 8),
                    (9, y - anchor + 11, 6),
                    metal,
                    1,
                )
                box(
                    f"Rear overpass upright {lane} at {x}",
                    (x, anchor, (z - 8) / 2),
                    (11, 12, z - 8),
                    metal,
                    1,
                )


def clutter(colors: Palette) -> None:
    body, foam = colors["Trim"], colors["Foam"]
    cup = disk("Damped headphone ear cup", (65, 214, 16), 36, 31, body)
    cup.rotation_euler.x = radians(-8)
    disk(
        "Damped headphone foam pad", (65, 214, 31), 29, 9, foam
    ).rotation_euler.x = radians(-8)
    disk("Matching ear cup", (162, 238, 14), 30, 27, body).rotation_euler.x = radians(
        12
    )
    tube(
        "Headphone band",
        [(65, 227, 22), (80, 275, 26), (110, 291, 27), (154, 278, 24), (162, 241, 21)],
        6,
        foam,
    )
    box("Spare fabric pouch", (148, -280, 12), (85, 50, 23), colors["Cloth"], 7)
    box("Blank note pad", (944, 284, 9), (57, 56, 16), colors["Note"], 1.5)
    pen = box(
        "Retractable mechanical pencil",
        (867, -265, 5.2),
        (100, 7, 9),
        colors["Note"],
        3,
    )
    pen.rotation_euler.z = radians(-14)
    for x in (347, 684):
        for y in (-324, 325):
            disk("Desk edge screw", (x, y, 0.6), 3, 1.2, colors["Brushed aluminum"])
