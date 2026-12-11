"""Patio meshes, colored inlays and finite casting hardware."""

from math import cos, hypot, pi, sin
from random import Random

import bpy

from spatial_benchmark.blender import geometry as g
from spatial_benchmark.blender.objects import cube, cylinder
from spatial_benchmark.dataset.case import Point
from spatial_benchmark.dataset.cases.case_038_patio_cord.layout import (
    ANCHORS,
    HEIGHTS,
    OPTIONS,
    POST,
    STAKE_FOOTS,
    TAG_RADII,
    TILE,
    Courtyard,
    meters,
)

Material = bpy.types.Material
Object = bpy.types.Object
Color = tuple[float, float, float]


def matte(name: str, color: Color, ambient: float = 0.22) -> Material:
    surface = g.material(name, color, shader="diffuse")
    tree = surface.node_tree
    diffuse = next(node for node in tree.nodes if node.type == "BSDF_DIFFUSE")
    output = next(node for node in tree.nodes if node.type == "OUTPUT_MATERIAL")
    fill = tree.nodes.new("ShaderNodeEmission")
    fill.inputs["Color"].default_value = (*color, 1)
    fill.inputs["Strength"].default_value = ambient
    mix = tree.nodes.new("ShaderNodeAddShader")
    tree.links.new(diffuse.outputs[0], mix.inputs[0])
    tree.links.new(fill.outputs[0], mix.inputs[1])
    tree.links.new(mix.outputs[0], output.inputs[0])
    surface.cycles.emission_sampling = "NONE"
    return surface


def palette(detail: bool) -> dict[str, Material]:
    colors = {
        "grout": (0.236, 0.182, 0.141),
        "seam": (0.107, 0.225, 0.208),
        "anchor": (0.49, 0.085, 0.053),
        "ink": (0.065, 0.038, 0.028),
        "letter": (0.82, 0.73, 0.50),
        "plate": (0.085, 0.23, 0.24),
        "foot": (0.028, 0.19, 0.37),
        "shaft": (0.042, 0.16, 0.20),
        "cap": (0.085, 0.38, 0.42),
        "strap": (0.075, 0.079, 0.066),
        "tag": (0.44, 0.27, 0.11),
        "wood": (0.30, 0.15, 0.068),
        "pot": (0.44, 0.21, 0.098),
        "leaf": (0.095, 0.23, 0.061),
    }
    colors |= {
        f"tile{i}": (0.46 + i * 0.014, 0.306 + i * 0.012, 0.196 + i * 0.011)
        for i in range(5)
    }
    materials = {name: matte(name, color) for name, color in colors.items()}
    if detail:
        for name in (f"tile{i}" for i in range(5)):
            pigment(materials[name], colors[name])
    return materials


def pigment(material: Material, color: Color) -> None:
    """Introduce fine fixed matte pigment without normal or reflectance cues."""
    tree = material.node_tree
    coordinates = tree.nodes.new("ShaderNodeTexCoord")
    noise = tree.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 114
    noise.inputs["Detail"].default_value = 2.2
    tree.links.new(coordinates.outputs["Object"], noise.inputs["Vector"])
    ramp = tree.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (*(0.91 * c for c in color), 1)
    ramp.color_ramp.elements[1].color = (*(1.07 * c for c in color), 1)
    tree.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    for node in tree.nodes:
        if node.type in {"BSDF_DIFFUSE", "EMISSION"}:
            tree.links.new(ramp.outputs["Color"], node.inputs["Color"])


def mesh(
    name: str, vertices: list[Point], faces: list[tuple[int, ...]], material: Material
) -> Object:
    data = bpy.data.meshes.new(name)
    data.from_pydata([meters(vertex) for vertex in vertices], [], faces)
    data.update()
    obj = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(obj)
    obj.data.materials.append(material)
    return obj


def on_floor(
    name: str, x: float, y: float, size: float, z: float, mat: Material
) -> Object:
    h = size / 2
    return mesh(
        name,
        [(x - h, y - h, z), (x + h, y - h, z), (x + h, y + h, z), (x - h, y + h, z)],
        [(0, 1, 2, 3)],
        mat,
    )


def disk(
    name: str, x: float, y: float, z: float, radius: float, material: Material
) -> Object:
    points = [
        (x + radius * cos(i * pi / 24), y + radius * sin(i * pi / 24), z)
        for i in range(48)
    ]
    return mesh(name, points, [tuple(range(48))], material)


def ink(
    name: str, word: str, x: float, y: float, z: float, size: float, mat: Material
) -> None:
    data = bpy.data.curves.new(name, type="FONT")
    data.body = word
    data.align_x = "CENTER"
    data.align_y = "CENTER"
    data.size = size * TILE
    obj = bpy.data.objects.new(name, data)
    obj.location = meters((x, y, z))
    bpy.context.scene.collection.objects.link(obj)
    obj.data.materials.append(mat)
    obj.visible_shadow = False


def paving(materials: dict[str, Material]) -> None:
    vertices, faces, colors = [], [], []
    cuts = (0.0, 0.006, 0.994, 1.0)
    for x in range(-3, 15):
        for y in range(-9, 11):
            for ix, (x0, x1) in enumerate(zip(cuts[:-1], cuts[1:], strict=True)):
                for iy, (y0, y1) in enumerate(zip(cuts[:-1], cuts[1:], strict=True)):
                    vertices.extend(
                        [
                            (x + x0, y + y0, 0),
                            (x + x1, y + y0, 0),
                            (x + x1, y + y1, 0),
                            (x + x0, y + y1, 0),
                        ]
                    )
                    faces.append(tuple(range(len(vertices) - 4, len(vertices))))
                    if ix == iy == 1:
                        colors.append((x * 13 + y * 7) % 5)
                    elif (ix == 0 and x in (1, 10)) or (ix == 2 and x + 1 in (1, 10)):
                        colors.append(6)
                    else:
                        colors.append(5)
    path = mesh(
        "Coplanar sandstone and grout patio", vertices, faces, materials["tile0"]
    )
    path.visible_shadow = False
    for name in ("tile1", "tile2", "tile3", "tile4", "grout", "seam"):
        path.data.materials.append(materials[name])
    for face, color in zip(path.data.polygons, colors, strict=True):
        face.material_index = color
    for x, y in sorted(set().union(*ANCHORS.values())):
        stud = disk(
            f"Fixed survey stud {x} {y}", x, y, 0.00003, 0.055, materials["anchor"]
        )
        stud.visible_shadow = False
        ink(
            "Grout registration number",
            f"{x}, {y}",
            x + 0.16,
            y - 0.075,
            0.00005,
            0.096,
            materials["ink"],
        )


def numbered_tiles(world: Courtyard, materials: dict[str, Material]) -> None:
    for letter, (x, y) in zip(OPTIONS, world.marks, strict=True):
        on_floor(
            "Full tile colored marker",
            x + 0.5,
            y + 0.5,
            0.965,
            0.001,
            materials["plate"],
        )
        ink(
            f"Tile letter {letter}",
            letter,
            x + 0.5,
            y + 0.5,
            0.002,
            0.41,
            materials["letter"],
        )


def prism(
    name: str,
    boundary: list[Point],
    thickness: float,
    shift: tuple[float, float],
    material: Material,
) -> Object:
    size = len(boundary)
    bottom = [
        (x + thickness * shift[0], y + thickness * shift[1], z - thickness)
        for x, y, z in boundary
    ]
    sides = [(i, (i + 1) % size, (i + 1) % size + size, i + size) for i in range(size)]
    return mesh(
        name,
        boundary + bottom,
        [tuple(range(size)), tuple(reversed(range(size, size * 2))), *sides],
        material,
    )


def strip(
    name: str,
    start: Point,
    stop: Point,
    width: float,
    shift: tuple[float, float],
    material: Material,
) -> Object:
    dx = stop[0] - start[0] + (stop[2] - start[2]) * shift[0]
    dy = stop[1] - start[1] + (stop[2] - start[2]) * shift[1]
    length = hypot(dx, dy)
    px, py = dy * width / (2 * length), -dx * width / (2 * length)
    surface = [
        (start[0] - px, start[1] - py, start[2]),
        (stop[0] - px, stop[1] - py, stop[2]),
        (stop[0] + px, stop[1] + py, stop[2]),
        (start[0] + px, start[1] + py, start[2]),
    ]
    return prism(name, surface, 0.003, shift, material)


def calibration_post(materials: dict[str, Material]) -> None:
    x, y = map(float, POST)
    z = float(HEIGHTS[0])
    cylinder(
        "Round blue foot",
        meters((x, y, 0.009)),
        0.227 * TILE,
        0.018 * TILE,
        materials["foot"],
    )
    cylinder(
        "Upright post shaft",
        meters((x, y, z / 2)),
        0.026 * TILE,
        z * TILE,
        materials["shaft"],
    )
    cylinder(
        "Round calibration cap",
        meters((x, y, z - 0.009)),
        0.25 * TILE,
        0.018 * TILE,
        materials["cap"],
    )


def casting_hardware(world: Courtyard, materials: dict[str, Material]) -> list[Object]:
    light = tuple(map(float, world.shift))
    points = [
        (*map(float, state), float(height))
        for state, height in zip((world.low, world.high), HEIGHTS[1:], strict=True)
    ]
    low, high = points
    objects = []
    for i, (center, radius, shape) in enumerate(
        zip(points, TAG_RADII, (48, 3), strict=True)
    ):
        x, y, z = center
        angles = [pi / 2 + j * 2 * pi / shape for j in range(shape)]
        label = "Round low end tag" if not i else "Triangular high end tag"
        outlines = [
            (x + radius * cos(angle), y + radius * sin(angle), z) for angle in angles
        ]
        objects.append(prism(label, outlines, 0.012, light, materials["tag"]))
    objects.append(
        strip("Straight decoration cord", low, high, 0.032, light, materials["strap"])
    )
    for i, (foot, point) in enumerate(zip(STAKE_FOOTS, points, strict=True)):
        fx, fy = map(float, foot)
        objects.append(
            strip(
                f"Fixed footing adjustable brace {i}",
                (fx - 0.015 * light[0], fy - 0.015 * light[1], 0.015),
                point,
                0.029,
                light,
                materials["strap"],
            )
        )
        objects.append(
            cylinder(
                f"Brace floor socket {i}",
                meters((fx, fy, 0.012)),
                0.045 * TILE,
                0.024 * TILE,
                materials["shaft"],
            )
        )
    return objects


def cafe_clutter(materials: dict[str, Material]) -> list[str]:
    objects = []
    objects.append(
        cube(
            "Patio fixed teak bench",
            meters((10.84, 3.55, 1.02)),
            meters((0.65, 2.75, 0.12)),
            materials["wood"],
            0.014,
        )
    )
    for y in (2.44, 4.66):
        objects.append(
            cube(
                "Patio bench metal leg",
                meters((10.84, y, 0.46)),
                meters((0.12, 0.14, 0.96)),
                materials["shaft"],
                0.004,
            )
        )
    objects.append(
        cube(
            "Patio sidewall stone curb",
            meters((10.95, 5.45, 0.09)),
            meters((0.24, 6.6, 0.18)),
            materials["grout"],
            0.008,
        )
    )
    random = Random(312)
    for x, y in ((0.68, 6.75), (10.44, 6.44)):
        objects.append(
            cylinder(
                "Cafe terracotta planter",
                meters((x, y, 0.27)),
                0.34 * TILE,
                0.55 * TILE,
                materials["pot"],
            )
        )
        for _ in range(7):
            dx, dy = random.uniform(-0.22, 0.22), random.uniform(-0.22, 0.22)
            bpy.ops.mesh.primitive_ico_sphere_add(
                subdivisions=1,
                radius=0.19 * TILE,
                location=meters((x + dx, y + dy, 0.59 + random.uniform(0.0, 0.13))),
            )
            leaf = bpy.context.object
            leaf.name = "Flat cafe planter foliage"
            leaf.scale = (1.1, 0.9, 0.47)
            leaf.data.materials.append(materials["leaf"])
            objects.append(leaf)
    objects.append(
        cylinder(
            "Round cafe side table",
            meters((5.45, 6.84, 1.24)),
            0.49 * TILE,
            0.12 * TILE,
            materials["wood"],
        )
    )
    objects.append(
        cylinder(
            "Cafe table column",
            meters((5.45, 6.84, 0.62)),
            0.055 * TILE,
            1.24 * TILE,
            materials["shaft"],
        )
    )
    objects.append(
        cylinder(
            "Cafe iced-drink cup",
            meters((5.40, 6.78, 1.39)),
            0.092 * TILE,
            0.19 * TILE,
            materials["letter"],
        )
    )
    return [obj.name for obj in objects]
