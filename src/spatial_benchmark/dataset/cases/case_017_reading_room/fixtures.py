"""Mesh assembly for the reading-room chests, runners and floor."""

from itertools import product

import bpy

from spatial_benchmark.blender import geometry as g
from spatial_benchmark.blender.objects import cube, cylinder
from spatial_benchmark.dataset.cases.case_017_reading_room.layout import (
    BODY_HALF,
    BOLT_HALF,
    BOLT_Z,
    CHEST_TOP,
    FLOOR_STUDS,
    NATIVE_REFERENCE_INK,
    ROOM_CENTERS,
    RUNNER_HALF_WIDTH,
    RUNNER_Y,
    TOY_BASE_Z,
    Point,
    Pose,
    World,
    XY,
    meters,
)

Object = bpy.types.Object
Material = bpy.types.Material
Palette = dict[str, Material]


def to_linear(value: int) -> float:
    x = value / 255
    return x / 12.92 if x < 0.04045 else ((x + 0.055) / 1.055) ** 2.4


def palette(gray: bool) -> Palette:
    colors = {
        "wall": (0.52, 0.49, 0.44),
        "plank": (0.44, 0.31, 0.20),
        "plank medium": (0.41, 0.28, 0.184),
        "plank warm": (0.47, 0.32, 0.20),
        "plank dark": (0.38, 0.265, 0.17),
        "subfloor": (0.21, 0.16, 0.12),
        "oak": (0.38, 0.24, 0.14),
        "oak dark": (0.225, 0.15, 0.09),
        "oak light": (0.50, 0.33, 0.19),
        "linen": (0.17, 0.27, 0.29),
        "linen seam": (0.11, 0.19, 0.21),
        "hinge": (0.37, 0.34, 0.28),
        "brass": (0.50, 0.39, 0.17),
        "duck": (0.84, 0.50, 0.055),
        "beak": (0.68, 0.24, 0.045),
        "eye": (0.018, 0.014, 0.011),
        "paper": (0.64, 0.54, 0.41),
        "book blue": (0.14, 0.22, 0.30),
        "book red": (0.33, 0.16, 0.14),
        "book tan": (0.45, 0.34, 0.22),
        "book green": (0.20, 0.26, 0.17),
        "pillow": (0.43, 0.28, 0.18),
        "pillow blue": (0.10, 0.20, 0.24),
        "ceramic": (0.29, 0.24, 0.21),
        "leaf": (0.125, 0.24, 0.10),
    }
    result = {}
    for name, color in colors.items():
        if gray and name in {
            "wall",
            "plank",
            "plank medium",
            "plank warm",
            "plank dark",
            "oak",
        }:
            color = (sum(color) / 3,) * 3
        result[name] = g.material(name, color, shader="diffuse")

    for name, color in NATIVE_REFERENCE_INK.items():
        # The thin cue surfaces receive stable flat survey lighting. They are
        # attached to real opaque meshes and still participate in first hits.
        result[name] = g.material(name, tuple(map(to_linear, color)))
    return result


def box(
    name: str, center: Point, size: Point, surface: Material, bevel: float = 0
) -> Object:
    return cube(name, meters(center), meters(size), surface, bevel=bevel / 1000)


def disk(
    name: str, center: Point, radius: float, height: float, surface: Material
) -> Object:
    return cylinder(name, meters(center), radius / 1000, height / 1000, surface)


def ball(name: str, center: Point, extent: Point, surface: Material) -> Object:
    bpy.ops.mesh.primitive_uv_sphere_add(
        segments=20, ring_count=12, location=meters(center)
    )
    obj = bpy.context.object
    obj.name = name
    obj.scale = meters(extent)
    obj.data.materials.append(surface)
    for polygon in obj.data.polygons:
        polygon.use_smooth = True
    return obj


def mark(name: str, point: Point, size: float, surface: Material) -> Object:
    glyph = bpy.data.curves.new(f"Letter surface {name}", "FONT")
    glyph.body = name
    glyph.align_x = "CENTER"
    glyph.align_y = "CENTER"
    glyph.size = size / 1000
    glyph.extrude = 0.0005
    text = bpy.data.objects.new(f"Floor panel letter {name}", glyph)
    bpy.context.collection.objects.link(text)
    text.location = meters(point)
    text.rotation_euler.z = 3.141592653589793
    text.data.materials.append(surface)
    return text


def toy_duck(name: str, local: Pose, toy: XY, m: Palette) -> None:
    x, y = toy
    center_x, center_y = local.put(toy)
    disk(
        f"{name} seated wooden base",
        (center_x, center_y, TOY_BASE_Z - 9),
        65,
        18,
        m["duck"],
    )
    disk(
        f"{name} round base center",
        (center_x, center_y, TOY_BASE_Z + 1),
        12,
        2,
        m["toy fastener"],
    )
    # The low off-centre body and head leave the circular index clearly exposed.
    ball(
        f"{name} wooden duck body",
        (*local.put((x + 32, y + 29)), 405),
        (32, 38, 31),
        m["duck"],
    )
    ball(
        f"{name} wooden duck head",
        (*local.put((x + 46, y + 51)), 458),
        (25, 22, 24),
        m["duck"],
    )
    box(
        f"{name} duck beak",
        (*local.put((x + 46, y + 79)), 449),
        (23, 28, 13),
        m["beak"],
        4,
    )
    ball(f"{name} duck eye", (*local.put((x + 60, y + 55)), 475), (5, 4, 4), m["eye"])
    for d in (-1, 1):
        box(
            f"{name} saddle clip {d}",
            (*local.put((x + 72 * d, y - 4)), 377),
            (20, 75, 9),
            m["hinge"],
            3,
        )


def chest(
    name: str, pose: Pose, m: Palette, toy: XY | None = None, opened: bool = False
) -> None:
    w, d = BODY_HALF

    def part(tag: str, p: Point, dims: Point, color: str, bevel: float = 0) -> None:
        box(f"{name} {tag}", (*pose.put(p[:2]), p[2]), dims, m[color], bevel)

    part("skirt", (0, 0, 53), (2 * w, 2 * d, 84), "oak dark", 9)
    part("solid floor", (0, 0, 124), (2 * w, 2 * d, 60), "oak", 8)
    for sign in (-1, 1):
        part("short side", (sign * (w - 31), 0, 355), (62, 2 * d - 6, 410), "oak", 10)
        part("long side", (0, sign * (d - 33), 355), (2 * w - 118, 66, 410), "oak", 10)
        part(
            "edge apron",
            (0, sign * (d - 11), 112),
            (2 * w - 18, 29, 28),
            "oak light",
            5,
        )

    part("organizer base", (0, 0, 328), (2 * w - 146, 2 * d - 152, 58), "linen", 10)
    part("organizer spine", (0, -12, 378), (2 * w - 153, 58, 75), "oak", 9)
    part("organizer divide", (0, 214, 378), (58, 350, 75), "oak", 7)
    for x in (-410, 410):
        part("wood organizer clip pad", (x, 125, 351), (199, 195, 14), "oak dark", 11)
    if toy is not None:
        toy_duck(name, pose, toy, m)

    if opened:
        part("upright lid wood", (0, 477, 959), (1534, 63, 852), "oak dark", 9)
        part("upright upholstered panel", (0, 465, 952), (1490, 28, 800), "linen", 8)
    else:
        part(
            "closed opaque lid",
            (0, 0, 538),
            (2 * w - 12, 2 * d - 12, 36),
            "oak dark",
            7,
        )
        part("upholstered top", (0, 0, 550), (1450, 705, 24), "linen", 11)
        for y in range(-270, 271, 90):
            part(
                "fabric tuft seam",
                (0, y, CHEST_TOP + 0.3),
                (1390, 2, 0.6),
                "linen seam",
            )
    part("front strap", (0, -423, 564), (239, 55, 14), "strap", 4)
    for x in (-84, 84):
        part("front strap rivet", (x, -423, 571.6), (15, 15, 1.2), "hinge", 2)
    for x in (-360, 360):
        part("steel rear hinge", (x, 420, 565), (107, 35, 11), "hinge", 3)
        part("hinge barrel", (x, 438, 572), (96, 11, 8), "brass", 3)
    for i, (x, y) in enumerate(
        product((-BOLT_HALF[0], BOLT_HALF[0]), (-BOLT_HALF[1], BOLT_HALF[1]))
    ):
        part("Corner screw cleat", (x, y, 562), (98, 92, 8), "oak dark", 4)
        disk(
            f"{name} rim screw {i}", (*pose.put((x, y)), BOLT_Z - 1.5), 23, 3, m["bolt"]
        )


def floor_planks(m: Palette) -> None:
    box("Continuous timber subfloor", (0, 1370, -37), (7410, 4970, 68), m["subfloor"])
    tones = ["plank", "plank medium", "plank warm", "plank dark"]
    for col, x in enumerate(range(-3585, 3690, 230)):
        y = -1095 - 100 * (col % 4)
        row = 0
        while y < 3830:
            start, stop = max(y, -1095), min(y + 738, 3830)
            if stop - start > 4:
                box(
                    "Oak floorboard",
                    (x, (start + stop) / 2, -4),
                    (228, stop - start, 8),
                    m[tones[(3 * col + row * row) % len(tones)]],
                    1.5,
                )
            y += 740
            row += 1


def runner(lane: int, m: Palette) -> None:
    x = ROOM_CENTERS[lane][0]
    near, far = RUNNER_Y
    box(
        f"Patterned runner {lane}",
        (x, (near + far) / 2, 2.5),
        (2 * RUNNER_HALF_WIDTH, far - near, 5),
        m[f"runner {lane}"],
        2,
    )
    motif = m[f"runner motif {lane}"]
    for y in range(285, 2095, 154):
        if lane == 0:
            box("Stitched crossbar", (x, y, 5.3), (224, 13, 0.6), motif)
            box("Stitched cross stem", (x, y, 5.7), (15, 64, 0.6), motif)
        else:
            for dx in (-104, 0, 104):
                disk("Raised motif tuft", (x + dx, y, 5.3), 19, 0.6, motif)
    for sign in (-1, 1):
        box(
            "Woven selvage",
            (x + sign * 279, (near + far) / 2, 5.4),
            (7, far - near - 19, 0.8),
            motif,
        )


def panels(world: World, m: Palette) -> None:
    for panel in world.panels():
        x, y = panel.center
        hx, hy = panel.half
        box(
            f"Floor panel {panel.name}",
            (x, y, 3.5),
            (2 * hx, 2 * hy, 7),
            m[f"panel {panel.name}"],
        )
        mark(panel.name, (x, y, 7.7), 215, m["inlay white"])


def shelves(m: Palette) -> None:
    for wing in (-1, 1):
        x = wing * 1720
        box("Alcove bookcase body", (x, 3590, 437), (1680, 338, 872), m["oak dark"], 10)
        box("Bookcase front shelf", (x, 3410, 842), (1684, 36, 28), m["oak light"], 3)
        for i in range(12):
            x0 = x - 715 + 127 * i
            z = 910 + 9 * (i % 4)
            surface = m[("book red", "book blue", "book tan", "book green")[i % 4]]
            box(
                "Illustrated book spine",
                (x0, 3472 + 10 * (i % 2), z),
                (90 + 4 * (i % 3), 83, 88 + 8 * (i % 5)),
                surface,
                3,
            )
            box(
                "Book top pages",
                (x0, 3482 + 10 * (i % 2), z + 44 + 4 * (i % 5)),
                (81 + 4 * (i % 3), 68, 3),
                m["paper"],
                1,
            )
    box("Shared alcove divider", (0, 2870, 450), (430, 1560, 896), m["wall"], 8)
    box("Divider oak cap", (0, 2870, 908), (450, 1570, 25), m["oak light"], 4)


def library(m: Palette, world: World) -> None:
    floor_planks(m)
    for sign in (-1, 1):
        box(
            "Painted library side wall",
            (sign * 3603, 1690, 1100),
            (164, 4210, 2200),
            m["wall"],
            7,
        )
        box(
            "Library doorway post",
            (sign * 3040, 0, 1250),
            (315, 151, 2500),
            m["oak light"],
            10,
        )
    box(
        "Rear wall and reading alcoves",
        (0, 3820, 1100),
        (7206, 160, 2200),
        m["wall"],
        8,
    )
    shelves(m)
    for idx, (point, color) in enumerate(FLOOR_STUDS):
        disk(f"Fixed floor inlay {idx}", (*point, 1), 39, 2, m[f"stud {idx}"])
    for index in (0, 1):
        runner(index, m)
    panels(world, m)


def library_clutter(m: Palette) -> None:
    for x, y, w, h, hue in (
        (-3100, 3050, 312, 339, "pillow"),
        (3095, 3100, 340, 300, "pillow blue"),
        (-3080, 570, 315, 280, "pillow blue"),
    ):
        box("Soft reading cushion", (x, y, 118), (w, h, 230), m[hue], 72)
        box("Cushion fabric seam", (x, y, 231), (w - 51, 3, 4), m["linen seam"], 1)
    for x, y in ((-3060, 1580), (3080, 1585)):
        disk("Terracotta plant pot", (x, y, 152), 137, 285, m["ceramic"])
        for i, (dx, dy) in enumerate(
            ((-53, 31), (49, -34), (28, 72), (-33, -64), (0, 0))
        ):
            ball(
                "Plant foliage", (x + dx, y + dy, 320 + i * 19), (43, 50, 91), m["leaf"]
            )


def preparation(m: Palette, toy: XY, clutter: bool) -> None:
    box("Cork preparation area", (0, 0, -26), (3020, 1950, 52), m["plank medium"], 8)
    chest("Open chest", Pose((0, 0), 1), m, toy, opened=True)
    if clutter:
        box("Folded knitted throw", (-969, 116, 29), (193, 386, 58), m["pillow"], 10)
        box("Flat paperback", (947, -230, 10), (124, 218, 20), m["book green"], 3)
