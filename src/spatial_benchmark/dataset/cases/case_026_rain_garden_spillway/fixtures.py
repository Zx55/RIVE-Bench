"""Native paving, survey fixtures and rain-garden context."""

from collections.abc import Callable
from math import cos, pi, sin
from random import Random

import bpy

from spatial_benchmark.blender import geometry as g
from spatial_benchmark.dataset.case import Point as Point3
from spatial_benchmark.dataset.cases.case_026_rain_garden_spillway.layout import (
    INLAYS,
    LEVEL_FIT,
    LEVEL_Z,
    PROFILE_FIT,
    Spillway,
    meters,
)

from spatial_benchmark.dataset.cases.case_026_rain_garden_spillway.witnesses import (
    ANCHOR_NAMES,
    COLORS,
)

from spatial_benchmark.dataset.cases.case_026_rain_garden_spillway.mesh import box
from spatial_benchmark.dataset.cases.case_026_rain_garden_spillway.park import grounds

Object = bpy.types.Object
Material = bpy.types.Material
RGB = tuple[int, int, int]
Surface = Callable[[float, float], float]


def linear(channel: float) -> float:
    s = channel / 255.0
    return s / 12.92 if s <= 0.04045 else ((s + 0.055) / 1.055) ** 2.4


def paint(name: str, rgb: RGB, grain: float = 0) -> Material:
    color = tuple(linear(channel) for channel in rgb)
    material = g.material(name, color)
    if not grain:
        return material

    tree = material.node_tree
    shader = next(node for node in tree.nodes if node.type == "EMISSION")
    position = tree.nodes.new("ShaderNodeNewGeometry")
    discard_z = tree.nodes.new("ShaderNodeVectorMath")
    discard_z.operation = "MULTIPLY"
    discard_z.inputs[1].default_value = (1, 1, 0)
    noise = tree.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 24
    noise.inputs["Detail"].default_value = 3
    ramp = tree.nodes.new("ShaderNodeValToRGB")
    for i, factor in enumerate((1 - grain, 1 + grain)):
        ramp.color_ramp.elements[i].color = (*[value * factor for value in color], 1)
    tree.links.new(position.outputs["Position"], discard_z.inputs[0])
    tree.links.new(discard_z.outputs[0], noise.inputs["Vector"])
    tree.links.new(noise.outputs["Fac"], ramp.inputs[0])
    tree.links.new(ramp.outputs[0], shader.inputs["Color"])
    return material


def polygon(
    name: str, vertices: list[Point3], faces: list[tuple[int, ...]], material: Material
) -> Object:
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata([meters(point) for point in vertices], [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    mesh.materials.append(material)
    return obj


def planar_box(
    name: str,
    x: tuple[float, float],
    y: tuple[float, float],
    height: Surface,
    top: Material,
    walls: Material,
    depth: float,
) -> Object:
    xy = [(x[0], y[0]), (x[1], y[0]), (x[1], y[1]), (x[0], y[1])]
    vertices = [(a, b, height(a, b)) for a, b in xy]
    obj = polygon(
        name,
        vertices + [(a, b, z - depth) for a, b, z in vertices],
        [(0, 1, 2, 3), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)],
        top,
    )
    obj.data.materials.append(walls)
    for side in list(obj.data.polygons)[1:]:
        side.material_index = 1
    return obj


def disk(
    name: str,
    at: Point3,
    radius: float,
    material: Material,
    face: int,
    surface: Surface | None = None,
) -> Object:
    basis = (
        ((1, 0, 0), (0, 1, 0)),
        ((1, 0, 0), (0, 0, 1)),
        ((0, 1, 0), (0, 0, 1)),
    )[face]
    vertices = []
    for step in range(48):
        angle = 2 * pi * step / 48
        x, y, z = (
            origin + radius * (u * cos(angle) + v * sin(angle))
            for origin, u, v in zip(at, *basis, strict=True)
        )
        if surface is not None:
            z += surface(x, y) - surface(*at[:2])
        vertices.append((x, y, z))
    return polygon(name, vertices, [tuple(range(48))], material)


def paving(world: Spillway, palette: dict[str, Material], dressed: bool) -> None:
    px, py = float(world.fall_x), float(world.fall_y)

    def height(x: float, y: float) -> float:
        return 4.05 - px * x - py * y

    stone_plane(height, palette)

    for role in (1, 2):
        end = 8 if role == 1 else 6
        interval = (-0.112, 8.16 if role == 1 else end)
        front, back = -0.012, 0.0
        x, y = (interval, (front, back)) if role == 1 else ((front, back), interval)
        face_height = (
            (lambda a, _b: height(a, 0)) if role == 1 else (lambda _a, b: height(0, b))
        )
        planar_box(
            f"Continuous survey fascia {role}",
            x,
            y,
            face_height,
            palette["fascia"],
            palette["fascia"],
            5.2,
        )
        masonry(role, end, face_height, palette)
        profile_fixtures(role, height, end, palette)

    for name, (x, y) in zip(ANCHOR_NAMES, INLAYS, strict=True):
        disk(
            f"Flush chart inlay {name}",
            (x, y, height(x, y) + 0.004),
            0.055,
            palette[name],
            0,
            height,
        )

    x, y = map(float, world.start)
    at = x, y, height(x, y)
    disk(
        "Brass disk outer inset",
        (x, y, at[2] + 0.005),
        0.145,
        palette["bronze"],
        0,
        height,
    )
    disk("Brass starting disk", (x, y, at[2] + 0.006), 0.115, palette["pin"], 0, height)

    planar_box(
        "Orange limit upper stone",
        (8, 8.158),
        (0, 6),
        height,
        palette["orange"],
        palette["orange"],
        0.014,
    )
    curb(world, height, palette)
    box(
        "Common high corner quoin",
        (-0.068, -0.068, 1.385),
        (0.136, 0.136, 5.77),
        palette["fascia"],
    )
    planar_box(
        "West return wall beside receiving drain",
        (-0.112, 0),
        (6, 7.14),
        lambda _x, y: height(0, y) + 0.19,
        palette["fascia"],
        palette["paver"],
        3.8,
    )
    planar_box(
        "South orange-end return",
        (8.158, 8.26),
        (-0.008, 6),
        lambda x, y: height(x, y),
        palette["paver"],
        palette["fascia"],
        4.0,
    )
    grounds(palette, dressed)


def stone_plane(height: Surface, palette: dict[str, Material]) -> None:
    def divisions(count: int) -> list[float]:
        return [0, *[x for i in range(1, count) for x in (i - 0.011, i + 0.011)], count]

    rng = Random(1840)
    xs, ys = divisions(8), divisions(6)
    vertices = [(x, y, height(x, y)) for y in ys for x in xs]
    faces, indices = [], []
    for y in range(len(ys) - 1):
        for x in range(len(xs) - 1):
            lower = y * len(xs) + x
            upper = lower + len(xs)
            faces.append((lower, lower + 1, upper + 1, upper))
            indices.append(0 if x % 2 or y % 2 else rng.randrange(1, 6))

    apron = polygon(
        "Single uninterrupted drainage plane", vertices, faces, palette["grout"]
    )
    for index in range(5):
        apron.data.materials.append(palette[f"stone{index}"])
    for face, index in zip(apron.data.polygons, indices, strict=True):
        face.material_index = index


def masonry(
    role: int, end: int, sloped_cap: Surface, palette: dict[str, Material]
) -> None:
    # Narrow horizontal mortar strips remain below the visible weathered cap.
    rng = Random(204 + role)
    for row in range(7):
        bottom = -0.25 + 0.68 * row
        high = bottom + 0.66
        for col in range(-2, end + 1):
            a = max(0.0, col + 0.47 * (row % 2) + 0.01)
            b = min(float(end), col + 0.47 * (row % 2) + 0.98)
            if a >= b:
                continue

            def cap(distance: float) -> float:
                x, y = (distance, 0) if role == 1 else (0, distance)
                return min(high, sloped_cap(x, y) - 0.032)

            aa, bb = cap(a), cap(b)
            if min(aa, bb) <= bottom:
                if max(aa, bb) <= bottom:
                    continue
                cut = a + (b - a) * (bottom - aa) / (bb - aa)
                if aa <= bottom:
                    a, aa = cut, bottom
                else:
                    b, bb = cut, bottom
            vertices = (
                [
                    (a, -0.014, bottom),
                    (b, -0.014, bottom),
                    (b, -0.014, bb),
                    (a, -0.014, aa),
                ]
                if role == 1
                else [
                    (-0.014, a, bottom),
                    (-0.014, b, bottom),
                    (-0.014, b, bb),
                    (-0.014, a, aa),
                ]
            )
            polygon(
                f"Cap-wall bond {role} {row}-{col}",
                vertices,
                [(0, 1, 2, 3)],
                palette[f"stone{rng.randrange(5)}"],
            )


def profile_fixtures(
    role: int, height: Surface, end: int, palette: dict[str, Material]
) -> None:
    def profile(u: float, z: float, depth: float) -> Point3:
        return (u, depth, z) if role == 1 else (depth, u, z)

    def bar(
        name: str,
        u: float,
        z: float,
        run: float,
        rise: float,
        material: str,
        step: float = 0,
    ) -> None:
        size = (run, 0.024, rise) if role == 1 else (0.024, run, rise)
        box(name, profile(u, z, -0.071 - step), size, palette[material])

    z = LEVEL_Z[role]
    lo, hi = LEVEL_FIT[role]
    mid = (lo + hi) / 2
    bar(f"Survey staff {role}", mid, z, hi - lo + 0.32, 0.123, "iron")
    bar(f"Spirit case {role}", mid, z, 0.68, 0.147, "bronze", 0.006)
    bar(f"Lime spirit vial {role}", mid, z, 0.47, 0.099, "vial", 0.012)
    bar(f"Centered spirit bubble {role}", mid, z, 0.124, 0.098, "glare", 0.018)
    for i, run in enumerate((lo, hi)):
        disk(
            f"Level witness {role}-{i}",
            profile(run, z, -0.088),
            0.055,
            palette["level"],
            role,
        )
    for i, run in enumerate(PROFILE_FIT[role]):
        x, y, _ = profile(run, 0, 0)
        z = height(x, y)
        disk(
            f"Rim socket {role}-{i}",
            profile(run, z, -0.047),
            0.119,
            palette["iron"],
            role,
        )
        disk(
            f"Apron witness {role}-{i}",
            profile(run, z, -0.049),
            0.068,
            palette["bolt"],
            role,
        )
    x, y, _ = profile(end - 0.19, 0, 0)
    # Recess the color plate so its face does not compete with the long staff.
    bar(
        f"Colored survey end {role}",
        end - 0.19,
        height(x, y) - 0.36,
        0.24,
        0.38,
        "orange" if role == 1 else "blue",
        step=-0.026,
    )


def plaque(
    letter: str, x: float, y: float, z: float, palette: dict[str, Material]
) -> None:
    box(
        f"Cast letter plate {letter}",
        (x, y, z),
        (0.44, 0.365, 0.027),
        palette["plaque"],
    )
    font = bpy.data.curves.new(f"Cut marking {letter}", "FONT")
    font.body = letter
    font.align_x = "CENTER"
    font.align_y = "CENTER"
    font.size = 0.27 * meters((1, 0, 0))[0]
    font.materials.append(palette["glare"])
    obj = bpy.data.objects.new(f"Slot label {letter}", font)
    bpy.context.collection.objects.link(obj)
    obj.location = meters((x, y, z + 0.018))
    obj.rotation_euler.z = pi


def curb(world: Spillway, height: Surface, palette: dict[str, Material]) -> None:
    cursor = 0.0
    for opening in sorted(world.mouths, key=lambda mouth: mouth.edges[0]):
        a, b = map(float, opening.edges)
        planar_box(
            f"Blue masonry before {opening.letter}",
            (cursor, a),
            (6, 6.44),
            height,
            palette["blue"],
            palette["lip_side"],
            0.43,
        )
        x, y = (a + b) / 2, 6.77
        planar_box(
            f"Channel {opening.letter} below curb",
            (a, b),
            (6, 6.44),
            lambda x, y: height(x, y) - 0.33,
            palette["mouth"],
            palette["mouth"],
            0.14,
        )
        box(
            f"Stone plaque pedestal {opening.letter}",
            (x, y, height(x, y) + 0.023),
            (0.44, 0.365, 0.25),
            palette["plaque"],
        )
        plaque(opening.letter, x, y, height(x, y) + 0.159, palette)
        cursor = b
    for name, x, y in (
        ("Last blue curb pier", (cursor, 8.158), (6, 6.44)),
        ("Tail of receiving channel", (0, 8.158), (6.44, 6.56)),
    ):
        planar_box(name, x, y, height, palette["blue"], palette["lip_side"], 0.43)
    planar_box(
        "Maintenance cap behind the drain",
        (0, 8.158),
        (6.56, 7.09),
        height,
        palette["paver"],
        palette["lip_side"],
        0.25,
    )


def materials() -> dict[str, Material]:
    palette = {name: paint(name, rgb) for name, rgb in COLORS.items()}
    natural = {
        "grout": ((134, 127, 114), 0.08),
        "fascia": ((111, 105, 92), 0.16),
        "paver": ((171, 155, 131), 0.18),
        "path": ((161, 158, 142), 0.27),
        "lip_side": ((55, 76, 81), 0.05),
        "plaque": ((65, 70, 70), 0),
        "iron": ((56, 60, 56), 0.06),
        "bronze": ((116, 88, 52), 0.06),
        "vial": ((133, 175, 76), 0),
        "glare": ((244, 247, 222), 0),
        "soil": ((88, 73, 53), 0.4),
        "mulch": ((115, 94, 62), 0.55),
        "leaves0": ((95, 117, 62), 0.4),
        "leaves1": ((74, 102, 48), 0.31),
        "leaves2": ((116, 134, 75), 0.23),
        "wood": ((133, 96, 63), 0.2),
    }
    for index, value in enumerate((169, 182, 191, 177, 185)):
        natural[f"stone{index}"] = ((value, value - 5, value - 18), 0.23)
    palette.update({name: paint(name, rgb, g) for name, (rgb, g) in natural.items()})
    return palette
