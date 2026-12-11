"""Native floor inlays, library architecture, and the opaque exhibit."""

from itertools import pairwise, product
from math import cos, floor, pi, sin

import bpy

from spatial_benchmark.blender import geometry as g
from spatial_benchmark.dataset.cases.case_004_exhibition_wing.layout import (
    ARROW,
    BLUE_STRIP,
    BRASS,
    GLOBE_COLOR,
    GLOBE_RADIUS,
    GLOBE_Z,
    MARK_INK,
    MAT_ARROW,
    MAT_COLOR,
    MOSAIC,
    NOTCH,
    PANEL,
    ROOM_SHIFT,
    ROW_COLOR,
    ROW_Y,
    SCREEN,
    TILE,
    Point,
    World,
    connector_centers,
    meters,
)

Color = tuple[int, int, int]
Material = bpy.types.Material
Obj = bpy.types.Object
Palette = dict[str, Material]

TONES = {
    "grout": (139, 128, 116),
    "limestone": (207, 196, 178),
    "cream": (216, 205, 187),
    "travertine": (199, 189, 173),
    "wall": (177, 172, 152),
    "cap": (140, 129, 110),
    "walnut": (107, 77, 55),
    "shelf": (142, 102, 73),
    "oak": (170, 126, 87),
    "linen": (191, 169, 126),
    "leather": (121, 93, 76),
    "plant": (69, 90, 66),
    "plant_light": (92, 112, 75),
    "pot": (163, 157, 141),
    "blue_book": (75, 93, 108),
    "orange_book": (154, 87, 49),
    "green_book": (86, 111, 79),
    "aged_metal": (120, 101, 65),
    "brass": BRASS,
    "axis": ARROW,
    "notch": NOTCH,
    "mat": MAT_COLOR,
    "mat_arrow": MAT_ARROW,
    "mark_ink": MARK_INK,
    "stud": ROW_COLOR,
    "board": PANEL,
    "globe": GLOBE_COLOR,
    "rim": (174, 151, 122),
    "ochre_rim": (230, 184, 104),
    "slate_rim": (138, 144, 138),
    "green_rim": (127, 164, 136),
    "blue_rim": (137, 169, 189),
    "blue_strip": BLUE_STRIP,
    **MOSAIC,
}


def srgb(n: int) -> float:
    value = n / 255
    return value / 12.92 if value <= 0.04045 else ((value + 0.055) / 1.055) ** 2.4


def palette() -> Palette:
    opaque = {
        "grout",
        "limestone",
        "cream",
        "travertine",
        "wall",
        "cap",
        "walnut",
        "shelf",
        "oak",
        "linen",
        "leather",
        "plant",
        "plant_light",
        "pot",
        "blue_book",
        "orange_book",
        "green_book",
        "aged_metal",
    }
    colors = {
        name: g.material(name, tuple(srgb(x) for x in color))
        for name, color in TONES.items()
    }
    for name in opaque:
        material = colors[name]
        tree = material.node_tree
        diffuse_color = tuple(srgb(x) for x in TONES[name])
        shade = tree.nodes.new("ShaderNodeNewGeometry")
        direct = tree.nodes.new("ShaderNodeVectorMath")
        direct.operation = "DOT_PRODUCT"
        direct.inputs[1].default_value = (0.44, -0.56, 0.70)
        tree.links.new(shade.outputs["Normal"], direct.inputs[0])
        fill = tree.nodes.new("ShaderNodeMapRange")
        fill.inputs["From Min"].default_value = -1.0
        fill.inputs["From Max"].default_value = 1.0
        fill.inputs["To Min"].default_value = 0.49
        fill.inputs["To Max"].default_value = 1.21
        tree.links.new(direct.outputs["Value"], fill.inputs["Value"])
        swatch = tree.nodes.new("ShaderNodeVectorMath")
        swatch.operation = "SCALE"
        swatch.inputs[0].default_value = diffuse_color
        tree.links.new(fill.outputs["Result"], swatch.inputs["Scale"])
        tree.links.new(
            swatch.outputs["Vector"], tree.nodes.get("Emission").inputs["Color"]
        )
    return colors


def cuboid(
    name: str,
    lo: Point,
    hi: Point,
    surface: Material,
) -> Obj:
    center = tuple((x + y) / 2 for x, y in zip(lo, hi, strict=True))
    extents = tuple(y - x for x, y in zip(lo, hi, strict=True))
    return g.block(name, meters(center), meters(extents), surface)


def rect(
    name: str,
    x: float,
    y: float,
    z: float,
    w: float,
    h: float,
    surface: Material,
) -> Obj:
    return cuboid(
        name,
        (x - w / 2, y - h / 2, z - 0.004),
        (x + w / 2, y + h / 2, z),
        surface,
    )


def mesh(
    name: str,
    vertices: list[Point],
    faces: list[tuple[int, ...]],
    surface: Material,
) -> Obj:
    data = bpy.data.meshes.new(name)
    data.from_pydata([meters(p) for p in vertices], [], faces)
    data.update()
    obj = bpy.data.objects.new(name, data)
    obj.data.materials.append(surface)
    bpy.context.collection.objects.link(obj)
    return obj


def polygon(name: str, vertices: list[Point], surface: Material) -> Obj:
    return mesh(name, vertices, [tuple(range(len(vertices)))], surface)


def disc(
    name: str,
    x: float,
    y: float,
    z: float,
    radius: float,
    surface: Material,
) -> Obj:
    return polygon(
        name,
        [
            (x + radius * cos(a * pi / 24), y + radius * sin(a * pi / 24), z)
            for a in range(48)
        ],
        surface,
    )


def limestone_floor(p: Palette) -> None:
    cuboid(
        "Continuous foundation and grout",
        (-32, -17.2, -0.24),
        (32, 30, -0.013),
        p["grout"],
    )
    vertices = [[], [], []]
    faces = [[], [], []]
    for x, y in product(range(-32, 32), range(-17, 30)):
        selection = (x + 3 * y + x * y) % 3
        indices = len(vertices[selection])
        vertices[selection].extend(
            [
                (x + a, y + b, 0)
                for a, b in (
                    (0.012, 0.012),
                    (0.988, 0.012),
                    (0.988, 0.988),
                    (0.012, 0.988),
                )
            ]
        )
        faces[selection].append(tuple(range(indices, indices + 4)))
    for i, material in enumerate(("limestone", "cream", "travertine")):
        mesh(f"Continuous grid {i}", vertices[i], faces[i], p[material])


def slant_wall(
    name: str,
    a: tuple[float, float],
    b: tuple[float, float],
    p: Palette,
    *,
    width: float = 0.22,
    top: float = 4.5,
) -> None:
    dx, dy = b[0] - a[0], b[1] - a[1]
    length = (dx**2 + dy**2) ** 0.5
    for height, thickness, color in ((top, width, "wall"), (0.18, width + 0.05, "cap")):
        nx, ny = -dy * thickness / (2 * length), dx * thickness / (2 * length)
        footprint = (
            (a[0] + nx, a[1] + ny),
            (b[0] + nx, b[1] + ny),
            (b[0] - nx, b[1] - ny),
            (a[0] - nx, a[1] - ny),
        )
        vertices = [(x, y, z) for z in (0, height) for x, y in footprint]
        mesh(
            name,
            vertices,
            [
                (0, 3, 2, 1),
                (4, 5, 6, 7),
                (0, 1, 5, 4),
                (1, 2, 6, 5),
                (2, 3, 7, 6),
                (3, 0, 4, 7),
            ],
            p[color],
        )


def wing_walls(world: World, p: Palette) -> None:
    # Connector walls bend only within the visibility-unique bands. Each opens
    # onto both rooms in the group without crossing the continuous slab.
    for (a, y), (b, Y) in pairwise(connector_centers(world)):
        for side in (-1, 1):
            left_or_right = 7.8 if side < 0 else 12.7
            if y >= 18.32:
                left_or_right = 7.8 if side < 0 else 16
            slant_wall(
                "Connected outer wing wall",
                (a + side * left_or_right, y),
                (b + side * left_or_right, Y),
                p,
            )
    for y in (-8.1, -2.80):
        # wide, visible foyer threshold and return walls, leaving the seam open
        for a, b in ((-6.9, -2.77), (2.77, 8.8)):
            slant_wall("Foyer doorway return", (a, y), (b, y), p, top=3.34)
            rect(
                "Threshold plinth", (a + b) / 2, y + 0.19, 0.025, b - a, 0.17, p["cap"]
            )
    for shift in ROOM_SHIFT.values():
        for x in (-3.1, 3.1):
            slant_wall("Foyer wall", (x, shift - 3.66), (x, shift + 1.28), p, top=3.5)
    blue_x, blue_y = world.positions()["blue"]
    slant_wall(
        "Solid display back wall",
        (blue_x - 9, blue_y + 4.84),
        (blue_x + 17, blue_y + 4.84),
        p,
        top=11.9,
    )


def bench(x: float, y: float, p: Palette, *, length: float = 1.50) -> None:
    for dx in (-0.36, 0.36):
        edge = x + length * dx
        cuboid(
            "Bench rigid leg",
            (edge - 0.05, y - 0.14, 0),
            (edge + 0.05, y + 0.14, 0.50),
            p["aged_metal"],
        )
    cuboid(
        "Oak bench frame",
        (x - length / 2, y - 0.23, 0.48),
        (x + length / 2, y + 0.23, 0.59),
        p["shelf"],
    )
    for i in range(3):
        rect(
            "Bench oak board",
            x,
            y + (i - 1) * 0.155,
            0.63,
            length - 0.025,
            0.125,
            p["oak"],
        )


def cabinet(x: float, y: float, p: Palette, *, width: float = 1.68) -> None:
    cuboid(
        "Bookcase back",
        (x - width / 2, y + 0.16, 0),
        (x + width / 2, y + 0.23, 2.65),
        p["walnut"],
    )
    for sign in (-1, 1):
        s = x + sign * width / 2
        cuboid(
            "Bookcase upright",
            (s - 0.05, y - 0.25, 0),
            (s + 0.05, y + 0.23, 2.67),
            p["oak"],
        )
    for row in range(4):
        z = 0.12 + 0.65 * row
        rect("Bookcase horizontal", x, y - 0.01, z, width, 0.48, p["shelf"])
        cursor = x - width / 2 + 0.08
        for i in range(6):
            w = 0.135 + ((i + 2 * row) % 3) * 0.042
            cuboid(
                "Book spine",
                (cursor, y - 0.19, z),
                (cursor + w, y + 0.13, z + 0.35 + 0.05 * ((row + 2 * i) % 4)),
                p[("linen", "blue_book", "orange_book", "green_book")[((i + row) % 4)]],
            )
            cursor += w + 0.012
    rect("Bookcase crown", x, y - 0.01, 2.67, width + 0.09, 0.55, p["oak"])


def planter(x: float, y: float, p: Palette) -> None:
    cuboid(
        "Limestone square ceramic pot",
        (x - 0.20, y - 0.20, 0),
        (x + 0.20, y + 0.20, 0.64),
        p["pot"],
    )
    for i in range(8):
        angle = pi * i / 4
        dx, dy = cos(angle), sin(angle)
        polygon(
            "Ficus leaf",
            [
                (x, y, 0.53),
                (x + 0.40 * dx, y + 0.40 * dy, 1.32),
                (x + 0.33 * dx - 0.12 * dy, y + 0.33 * dy + 0.12 * dx, 1.16),
            ],
            p["plant_light" if i % 2 else "plant"],
        )


def arrow(
    name: str,
    x: float,
    y: float,
    z: float,
    size: float,
    sign: int,
    surface: Material,
) -> Obj:
    coords = (
        (0, 0.63),
        (-0.41, 0.13),
        (-0.16, 0.13),
        (-0.16, -0.53),
        (0.16, -0.53),
        (0.16, 0.13),
        (0.41, 0.13),
    )
    return polygon(
        name, [(x + a * size, y + b * size * sign, z) for a, b in coords], surface
    )


def ring(x: float, y: float, p: Palette) -> None:
    vertices = [
        (x + radius * cos(i * pi / 32), y + radius * sin(i * pi / 32), 0.018)
        for radius in (0.30, 0.357)
        for i in range(64)
    ]
    faces = [(i, (i + 1) % 64, 64 + (i + 1) % 64, 64 + i) for i in range(64)]
    mesh("Ochre ring inner brass", vertices, faces, p["ochre_rim"])


def mosaic(
    kind: str,
    x: int,
    y: int,
    p: Palette,
    *,
    signature: int = 1,
) -> None:
    rect("Stone surround", x, y, 0.010, 0.96, 0.96, p["rim"])
    rect(f"Fixed inlay {kind}", x, y, 0.014, 0.84, 0.84, p[kind])
    if kind == "amber":
        ring(x, y, p)
        rect(
            "Ivory corner of ochre ring",
            x + signature * 0.25,
            y + 0.2675,
            0.024,
            0.26,
            0.245,
            p["notch"],
        )
    if kind == "origin":
        for sign in (-1, 1):
            rect(
                "Slate inner border",
                x + sign * 0.32,
                y,
                0.018,
                0.045,
                0.65,
                p["slate_rim"],
            )
            rect(
                "Slate inner border",
                x,
                y + sign * 0.32,
                0.018,
                0.65,
                0.045,
                p["slate_rim"],
            )
    if kind == "green":
        for sign in (-1, 1):
            rect(
                "Jade corner line",
                x + sign * 0.28,
                y,
                0.018,
                0.05,
                0.51,
                p["green_rim"],
            )
    if kind == "blue":
        rect("Blue horizontal stripe", x, y, 0.018, 0.62, 0.09, p["blue_rim"])
    arrow("Fixed wing direction", x, y, 0.029, 0.47, 1, p["axis"])


def marker_row(start: int, y: float, p: Palette) -> None:
    for x in range(start, start + 4):
        disc("Brass grid stud", x, y, 0.017, 0.064, p["brass"])


def bridge_fixtures(world: World, p: Palette, dressed: bool) -> None:
    sites = world.positions()
    rect("Charcoal continuation seam", 0, -8.736, 0.013, 0.068, 16.528, p["origin"])
    bx, by = sites["blue"]
    rect("Blue continuation strip", bx, by + 2.73, 0.013, 0.094, 4.50, p["blue_strip"])
    for name, (x, y) in sites.items():
        mosaic(kind=name, x=x, y=y, p=p)
        if name == "blue":
            continue
        orientation = -1 if name == "green" else 1
        wall = x - orientation * 1.52
        slant_wall("Gallery pier", (wall, y - 0.93), (wall, y + 0.98), p, top=2.5)
        bench(x + orientation * 1.54, y + 0.88, p)
        if dressed:
            cabinet(x - orientation * 2.56, y + 1.46, p)
            planter(x + orientation * 3.08, y - 0.45, p)
    a, b = sites["amber"]
    mosaic("amber", a - 3, b, p, signature=-1)
    offsets = (2.5, 3.5, 4.8)
    for i, (a, b) in enumerate(pairwise(sites.values())):
        middle = (a[0] + b[0] - (3 if i == 1 else 0)) / 2
        marker_row(floor(middle) - 1, a[1] + offsets[i], p)


def mat_rooms(world: World, p: Palette, dressed: bool) -> None:
    for role, shift in ROOM_SHIFT.items():
        bench(-1.67, shift + 0.15, p, length=1.62)
        bench(1.83, shift - 0.12, p, length=1.62)
        marker_row(-2, shift + 0.78, p)
        disc(
            "Fixed direction bronze surround",
            2.66,
            shift + 0.99,
            0.014,
            0.18,
            p["aged_metal"],
        )
        arrow("Fixed wing direction", 2.66, shift + 0.99, 0.026, 0.225, 1, p["axis"])
        if dressed:
            planter(-2.68, shift - 2.94, p)
            planter(2.68, shift - 3.05, p)
            cabinet(-3.67, shift + 0.76, p, width=0.61)
        start = (role - 6) * 2
        for mat in world.mats[start : start + 2]:
            x, y = float(mat.x), shift + float(mat.y)
            rect(f"Observer mat {mat.name}", x, y, 0.019, 0.745, 0.995, p["mat"])
            arrow(
                "Observer mat direction",
                x,
                y + 0.235 * mat.heading_y,
                0.029,
                0.29,
                mat.heading_y,
                p["mat_arrow"],
            )
            lettering = bpy.data.curves.new(f"Mat letter {mat.name}", "FONT")
            lettering.body = mat.name
            lettering.align_x = "CENTER"
            lettering.align_y = "CENTER"
            lettering.size = TILE * 0.31
            lettering.materials.append(p["mark_ink"])
            mounted = bpy.data.objects.new(f"Mat letter {mat.name}", lettering)
            mounted.location = meters((x, y - 0.136 * mat.heading_y, 0.028))
            bpy.context.collection.objects.link(mounted)


def isolated(obj: Obj) -> Obj:
    obj.visible_shadow = False
    obj.visible_diffuse = False
    obj.visible_glossy = False
    obj.visible_transmission = False
    return obj


def display(world: World, p: Palette, dressed: bool) -> list[Obj]:
    bx, by = world.positions()["blue"]

    def box(name: str, lower: Point, upper: Point, surface: str) -> Obj:
        return cuboid(
            name,
            (lower[0] + bx, lower[1] + by, lower[2]),
            (upper[0] + bx, upper[1] + by, upper[2]),
            p[surface],
        )

    box("Oak exhibition wall shelf", (-0.48, 3.66, 1.58), (8.48, 4.61, 1.71), "oak")
    for x in (-0.21, 4.13, 8.21):
        box(
            "Wall shelf iron bracket",
            (x - 0.06, 4.43, 0.92),
            (x + 0.06, 4.59, 1.58),
            "walnut",
        )
    for x, tint in ((0, "blue_strip"), (8, "orange_book")):
        box(
            "Exhibition floor strip",
            (x - 0.047, -3.4, 0.006),
            (x + 0.047, 4.63, 0.011),
            tint,
        )
    for x in range(9):
        disc("Blue-gray row stud", bx + x, by + ROW_Y, 0.016, 0.10, p["stud"])
    (a, b), (c, d), (e, f) = SCREEN
    box("Opaque display board", (a, c, e), (b, d, f), "board")
    for x in (a + 0.14, b - 0.14):
        box(
            "Display board metal support",
            (x - 0.035, c + 0.04, 0),
            (x + 0.035, d - 0.04, e),
            "walnut",
        )
    for x in (2.38, 3.66, 4.94):
        box("Exhibit placard", (x, c - 0.014, 3.10), (x + 0.74, c, 3.64), "linen")
        for i in range(3):
            box(
                "Placard line",
                (x + 0.105, c - 0.018, 3.22 + 0.09 * i),
                (x + 0.635 - 0.05 * i, c - 0.014, 3.25 + 0.09 * i),
                "cap",
            )
    box("Exhibition walnut dado", (-9, 4.605, 0.47), (17, 4.721, 0.66), "shelf")
    for x in (-3.8, 1.1, 5.9, 10.7):
        box("Wall frame", (x, 4.63, 4.6), (x + 1.22, 4.72, 5.50), "shelf")
        box(
            "Framed exhibit print",
            (x + 0.07, 4.609, 4.67),
            (x + 1.15, 4.63, 5.43),
            "linen",
        )
        for i in range(3):
            box(
                "Framed print line",
                (x + 0.21, 4.602, 4.80 + 0.14 * i),
                (x + 0.98, 4.609, 4.83 + 0.14 * i),
                "blue_book",
            )
    if dressed:
        cabinet(bx - 2.72, by + 3.78, p)
        cabinet(bx + 10.97, by + 3.78, p)
        planter(bx - 3.84, by + 2.55, p)
        planter(bx + 11.97, by + 2.80, p)
    lamp = float(world.lamp_x)
    base = box(
        "Lamp brass base",
        (lamp - 0.28, 3.77, 1.71),
        (lamp + 0.28, 4.23, 1.83),
        "aged_metal",
    )
    stem = box(
        "Lamp brass stem",
        (lamp - 0.034, 4.006, 1.82),
        (lamp + 0.034, 4.051, GLOBE_Z),
        "aged_metal",
    )
    # Shallow opaque shade. Its front is the symmetric, saturated witness plane.
    vertices = [
        (
            bx + lamp + GLOBE_RADIUS * cos(k * pi / 32),
            by + ROW_Y + dy,
            GLOBE_Z + GLOBE_RADIUS * sin(k * pi / 32),
        )
        for dy in (0, 0.024)
        for k in range(64)
    ]
    faces = [tuple(range(64)), tuple(range(127, 63, -1))]
    faces.extend((i, (i + 1) % 64, 64 + (i + 1) % 64, 64 + i) for i in range(64))
    globe = mesh("Lamp bright globe", vertices, faces, p["globe"])
    return [isolated(obj) for obj in (base, stem, globe)]
