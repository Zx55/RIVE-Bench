"""The reserve's deck, true-width bevels, adjusted post, and moveable sighting wing."""

from math import atan2, cos, pi, sin
from typing import TypeAlias

import bpy

from spatial_benchmark.blender import geometry as g
from spatial_benchmark.blender.objects import cube, cylinder
from spatial_benchmark.dataset.cases.archives.archived_case_022_wildlife_hide_sightlines.layout import (
    AXES,
    BEAD_RADIUS,
    FRAME_CENTERS,
    FRAME_HALF_WIDTH,
    FRAME_OUTER,
    JOIN_Y,
    LENS_TAGS,
    LEVEL_Z,
    ROOF_X,
    ROOF_Y,
    Face,
    Vec3,
    World,
)

Palette: TypeAlias = dict[str, bpy.types.Material]
Marks: TypeAlias = dict[str, tuple[Vec3, str | None]]


def wood(name: str, rgb: Vec3, fine: bool) -> bpy.types.Material:
    result = bpy.data.materials.new(name)
    result.use_nodes = True
    nodes = result.node_tree.nodes
    links = result.node_tree.links
    shader = nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = (*rgb, 1)
    shader.inputs["Roughness"].default_value = 0.91
    if fine:
        chart = nodes.new("ShaderNodeTexCoord")
        scale = nodes.new("ShaderNodeVectorMath")
        scale.operation = "MULTIPLY"
        scale.inputs[1].default_value = (2.5, 44.0, 18.0)
        noise = nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = 2.1
        noise.inputs["Detail"].default_value = 2.0
        colors = nodes.new("ShaderNodeValToRGB")
        colors.color_ramp.elements[0].color = (*(x * 0.78 for x in rgb), 1)
        colors.color_ramp.elements[1].color = (*(x * 1.19 for x in rgb), 1)
        links.new(chart.outputs["Generated"], scale.inputs[0])
        links.new(scale.outputs["Vector"], noise.inputs["Vector"])
        links.new(noise.outputs["Fac"], colors.inputs["Fac"])
        links.new(colors.outputs["Color"], shader.inputs["Base Color"])
    return result


def palette(fine: bool) -> Palette:
    tones = {
        "pine": (0.34, 0.232, 0.118),
        "fir": (0.33, 0.21, 0.116),
        "cedar": (0.27, 0.161, 0.077),
        "ash": (0.23, 0.28, 0.204),
        "roof": (0.124, 0.18, 0.157),
        "front": (0.38, 0.235, 0.13),
        "rear": (0.28, 0.156, 0.072),
        "trim": (0.52, 0.37, 0.222),
        "flooring": (0.37, 0.274, 0.151),
    }
    tones.update(
        {
            f"deck-{i}": (0.35 + i * 0.016, 0.253 + i * 0.011, 0.134 + i * 0.008)
            for i in range(5)
        }
    )
    mats = {name: wood(name, rgb, fine) for name, rgb in tones.items()}
    diffuse = {
        "soil": (0.202, 0.229, 0.164),
        "moss": (0.159, 0.225, 0.092),
        "wicker": (0.52, 0.393, 0.231),
        "iron": (0.09, 0.119, 0.111),
        "fern": (0.24, 0.41, 0.47),
        "wren": (0.57, 0.275, 0.116),
        "reed": (0.40, 0.48, 0.19),
        "owl": (0.47, 0.351, 0.54),
        "reed-leaf": (0.256, 0.33, 0.078),
        "grass": (0.247, 0.312, 0.139),
        "water": (0.09, 0.188, 0.173),
    }
    mats.update(
        {name: g.material(name, rgb, shader="diffuse") for name, rgb in diffuse.items()}
    )
    flat = {
        "cloth": (0.031, 0.044, 0.038),
        "black": (0.038, 0.05, 0.044),
        "mark": (0.89, 0.883, 0.775),
        "oxide": (0.24, 0.278, 0.242),
        "amber": (0.76, 0.43, 0.075),
        "teal": (0.084, 0.48, 0.46),
        "orange": (0.92, 0.275, 0.033),
        "wire": (0.39, 0.357, 0.265),
        "cream": (0.78, 0.758, 0.645),
        "brass": (0.81, 0.49, 0.10),
    }
    mats.update({name: g.material(name, rgb) for name, rgb in flat.items()})
    return mats


def rounded(
    name: str, xyz: Vec3, size: Vec3, surface: bpy.types.Material
) -> bpy.types.Object:
    return cube(name, xyz, size, surface, bevel=0.011)


def sphere(
    name: str, at: Vec3, radius: float, surface: bpy.types.Material
) -> bpy.types.Object:
    bpy.ops.mesh.primitive_uv_sphere_add(
        segments=24, ring_count=12, radius=radius, location=at
    )
    obj = bpy.context.object
    obj.name = name
    obj.data.materials.append(surface)
    for poly in obj.data.polygons:
        poly.use_smooth = True
    return obj


def deck(m: Palette, view: int) -> None:
    g.block("Reserve ground", (0, 2.85, -0.54), (26, 33.0, 0.32), m["soil"])
    bpy.ops.mesh.primitive_circle_add(
        vertices=54, radius=1, fill_type="NGON", location=(9.16, 8.25, -0.315)
    )
    pool = bpy.context.object
    pool.name = "Irregular reflecting pond"
    for i, vertex in enumerate(pool.data.vertices):
        wave = 1 + 0.045 * cos(6 * pi * i / 54) + 0.072 * sin(10 * pi * i / 54)
        vertex.co.x *= 4.9 * wave
        vertex.co.y *= 9.68 * wave
    pool.data.materials.append(m["water"])
    for k in range(82):
        y = -8.1 + (k + 0.5) * 0.28
        span = 8.5 if y < 7.80 else 12.65
        g.block(
            f"Deck timber {k}",
            (-0.42 if y > 7.80 else 0.0, y, -0.052),
            (span, 0.275, 0.104),
            m[f"deck-{(k * 7) % 5}"],
        )
    for x in (-4.0, 4.0):
        g.block(
            "Fixed site datum strip",
            (x, 2.97, 0.0025),
            (0.102, 22.1, 0.005),
            m["oxide"],
        )
        for y in (-5.4, -2.1, 1.3, 4.4, 7.36, 9.95, 12.05):
            g.block("Metal deck splice", (x, y, 0.005), (0.13, 0.27, 0.004), m["oxide"])
    if view in (3, 4):
        g.block(
            "Opaque fixed overlap eave", (0, 7.265, 3.67), (7.30, 0.69, 0.18), m["roof"]
        )


def datum(m: Palette, role: int) -> Marks:
    out: Marks = {}
    for side, x in (("left", -4.0), ("right", 4.0)):
        name = f"Deck datum {side}"
        if role in (3, 4):
            y = JOIN_Y
            cylinder(name, (x, y, 0.012), 0.092, 0.009, m["mark"])
            point = (x, y, 0.019)
        else:
            y = -8.05 if role == 5 else (2.755 if role == 6 else 5.785)
            g.block(
                "Level datum rail",
                (0, y + 0.025, LEVEL_Z),
                (8.22, 0.045, 0.024),
                m["oxide"],
            )
            tie = cylinder(name, (x, y, LEVEL_Z), 0.092, 0.012, m["mark"])
            tie.rotation_euler.x = pi / 2
            point = (x, y - 0.007, LEVEL_Z)
        out[f"datum.{side}"] = (point, name)
    return out


def board_on_frame(
    name: str,
    world: World,
    role: int,
    u: float,
    n: float,
    z: float,
    size: Vec3,
    finish: bpy.types.Material,
) -> bpy.types.Object:
    x, y = FRAME_CENTERS[role]
    a, b = AXES[role]
    at = (x + world.chart_shift + u * a - n * b, y + u * b + n * a, z)
    obj = g.block(name, at, size, finish)
    obj.rotation_euler.z = atan2(b, a)
    return obj


def side_frame(world: World, role: int, m: Palette, overhead: bool) -> Marks:
    finish = m["cedar" if role == 1 else "ash"]
    gap, sill, lintel, top = 1.53, 1.43, 2.83, 3.29
    for j in range(21):
        u = -FRAME_OUTER + (j + 0.5) * 2 * FRAME_OUTER / 21
        width = 2 * FRAME_OUTER / 21 - 0.003
        board_on_frame(
            f"Sighting frame {role} lower timber {j}",
            world,
            role,
            u,
            0,
            sill / 2,
            (width, 0.17, sill),
            finish,
        )
        board_on_frame(
            f"Sighting frame {role} upper timber {j}",
            world,
            role,
            u,
            0,
            (lintel + top) / 2,
            (width, 0.17, top - lintel),
            finish,
        )
    for sign in (-1, 1):
        u = sign * (gap + FRAME_OUTER) / 2
        board_on_frame(
            f"Sighting frame {role} jamb {sign}",
            world,
            role,
            u,
            0,
            (sill + lintel) / 2,
            (FRAME_OUTER - gap, 0.17, lintel - sill),
            finish,
        )
        board_on_frame(
            f"Window {role} edge lining {sign}",
            world,
            role,
            sign * (gap + 0.04),
            -0.098,
            (sill + lintel) / 2,
            (0.08, 0.036, lintel - sill + 0.16),
            m["trim"],
        )
    for z in (sill - 0.04, lintel + 0.04):
        board_on_frame(
            f"Window {role} ash trim",
            world,
            role,
            0,
            -0.10,
            z,
            (3.16, 0.042, 0.08),
            m["trim"],
        )

    board_on_frame(
        "Pale survey threshold",
        world,
        role,
        0,
        -0.104,
        LEVEL_Z + 0.043,
        (2 * FRAME_OUTER, 0.04, 0.086),
        m["mark"],
    )
    x, y = FRAME_CENTERS[role]
    a, b = AXES[role]
    marks: Marks = {
        "deck": ((x + world.chart_shift + 0.125 * b, y - 0.125 * a, LEVEL_Z), None)
    }
    for side, sign, color in (("left", -1, "amber"), ("right", 1, "teal")):
        u = sign * FRAME_HALF_WIDTH
        suffix = f"{role}.{side}"
        top_obj = board_on_frame(
            f"Survey top fixing {suffix}",
            world,
            role,
            u,
            0,
            top + 0.035,
            (0.136, 0.136, 0.070),
            m[color],
        )
        foot_obj = board_on_frame(
            f"Survey foot fixing {suffix}",
            world,
            role,
            u,
            -0.135,
            0.16,
            (0.132, 0.050, 0.132),
            m[color],
        )
        obj = top_obj if overhead else foot_obj
        point = tuple(obj.location)
        key = f"frame.{role}.{side}" if overhead else f"frame.{side}"
        marks[key] = (point, obj.name)
    return marks


def cover(world: World, palette: Palette) -> None:
    xmin, xmax = (x + world.chart_shift for x in ROOF_X)
    ymin, ymax = ROOF_Y
    roof = 3.58
    for j in range(18):
        x = xmin + (j + 0.5) * (xmax - xmin) / 18
        g.block(
            f"Canopy seam {j}",
            (x, (ymin + ymax) / 2, roof),
            ((xmax - xmin) / 18 - 0.001, ymax - ymin, 0.19),
            palette["roof"],
        )
    g.block(
        "Covered cedar canopy fascia",
        ((xmin + xmax) / 2, ymin, roof - 0.045),
        (xmax - xmin + 0.04, 0.073, 0.268),
        palette["cedar"],
    )
    for x in (xmin + 0.13, xmax - 0.13):
        for y in (ymin + 0.22, ymax - 0.21):
            g.block(
                "Canopy corner post", (x, y, 1.71), (0.17, 0.17, 3.42), palette["cedar"]
            )


def bead(world: World, m: Palette) -> Marks:
    x, y, z = world.target
    name = "Orange survey bead"
    sphere(name, (x, y, z), BEAD_RADIUS, m["orange"])
    cylinder(
        "Survey bead suspension", (x, y, (3.48 + z) / 2), 0.009, 3.48 - z, m["wire"]
    )
    return {"target": (world.target, name)}


def backdrop(m: Palette, role: int, s: float, world: World) -> None:
    if role <= 2:
        board_on_frame(
            "Closed side inspection curtain",
            world,
            role,
            0,
            7.90,
            1.62,
            (6.1, 0.035, 3.25),
            m["cloth"],
        )
        for i in range(25):
            u = -2.95 + i * 0.245
            board_on_frame(
                "Dark canvas seam",
                world,
                role,
                u,
                7.876,
                1.61,
                (0.011, 0.012, 3.18),
                m["black"],
            )
    else:
        g.block(
            "Temporary closed photograph backdrop",
            (0, s, 1.94),
            (8.83, 0.048, 4.16),
            m["cloth"],
        )
        for j in range(48):
            g.block(
                "Rolled canvas fine seam",
                (-4.37 + j * 0.185, s - 0.03, 1.94),
                (0.015, 0.012, 4.14),
                m["black"],
            )


def hexahedron(
    name: str,
    near: tuple[Vec3, ...],
    far: tuple[Vec3, ...],
    finish: bpy.types.Material,
    lining: bpy.types.Material,
    interior: int,
) -> None:
    mesh = bpy.data.meshes.new(name)
    faces = [
        (0, 3, 2, 1),
        (4, 5, 6, 7),
        *((j, (j + 1) % 4, (j + 1) % 4 + 4, j + 4) for j in range(4)),
    ]
    mesh.from_pydata([*near, *far], [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(finish)
    obj.data.materials.append(lining)
    mesh.polygons[interior].material_index = 1


def bevel_section(
    y: float, limits: tuple[float, float, float, float]
) -> tuple[tuple[Vec3, ...], ...]:
    a, b, c, d = limits
    outer_l, outer_r, base, top = -4.24, 4.24, -0.06, 3.76

    def rect(x0: float, x1: float, z0: float, z1: float) -> tuple[Vec3, ...]:
        return ((x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1))

    return (
        rect(outer_l, outer_r, base, c),
        rect(outer_l, outer_r, d, top),
        rect(outer_l, a, c, d),
        rect(b, outer_r, c, d),
    )


def baffle(kind: str, face: Face, m: Palette) -> Marks:
    y0, y1, near, far = face
    for edge, first, last, inside in zip(
        ("Sill", "Header", "Left jamb", "Right jamb"),
        bevel_section(y0, near),
        bevel_section(y1, far),
        (4, 2, 3, 5),
        strict=True,
    ):
        hexahedron(f"{kind} {edge}", first, last, m[kind], m["trim"], inside)
    for i in range(22):
        x = -4.18 + i * 0.386
        for low, high in ((0.01, near[2] - 0.12), (near[3] + 0.09, 3.72)):
            g.block(
                f"{kind} split cedar face seam",
                (x, y0 - 0.005, (low + high) / 2),
                (0.012, 0.014, high - low),
                m["cedar"],
            )
    for join, (y, mouth) in (("near", (y0, near)), ("far", (y1, far))):
        a, b, c, d = mouth
        # Front and back outlines stay exposed between the contrasting face and bevel materials.
        for axis, at in (
            ("left", (a - 0.014, y, (c + d) / 2)),
            ("right", (b + 0.014, y, (c + d) / 2)),
        ):
            g.block(
                f"{kind} {join} {axis} trim pin",
                at,
                (0.026, 0.013, d - c - 0.035),
                m["trim"],
            )
        for z in (c - 0.014, d + 0.014):
            g.block(
                f"{kind} {join} horizontal trim",
                ((a + b) / 2, y, z),
                (b - a - 0.035, 0.013, 0.026),
                m["trim"],
            )
    marks: Marks = {}
    for key, (y, mouth) in (("near", (y0, near)), ("far", (y1, far))):
        a, b, c, d = mouth
        marks[f"{key}.lower_left"] = ((a, y, c), None)
        marks[f"{key}.upper_right"] = ((b, y, d), None)
        marks[f"face.{kind}.{key}"] = ((0, y, 3.76), None)
    return marks


def sign(
    name: str, xyz: Vec3, size: float, mat: bpy.types.Material, horizontal: bool
) -> None:
    curve = bpy.data.curves.new(name, "FONT")
    curve.body = name.upper()
    curve.align_x = "CENTER"
    curve.align_y = "CENTER"
    curve.size = size
    obj = bpy.data.objects.new(name, curve)
    bpy.context.collection.objects.link(obj)
    obj.location = xyz
    obj.rotation_euler.x = 0 if horizontal else pi / 2
    obj.data.materials.append(mat)


def stations(world: World, m: Palette, role: int) -> Marks:
    marks: Marks = {}
    for letter, (x, y, z) in zip("ABCD", world.stations, strict=True):
        label = LENS_TAGS[letter]
        material = m[label]
        rounded(f"Cast {label} shoe", (x, y, 0.035), (0.32, 0.38, 0.07), m["iron"])
        rounded(
            f"Cedar mounting post {label}",
            (x, y, (z - 0.095) / 2),
            (0.19, 0.18, z - 0.095),
            material,
        )
        for displacement in (-0.104, 0.104):
            g.block(
                f"Sighting bracket {label}",
                (x + displacement, y, z - 0.017),
                (0.034, 0.154, 0.19),
                m["iron"],
            )
        bpy.ops.mesh.primitive_torus_add(
            major_segments=40,
            minor_segments=12,
            major_radius=0.087,
            minor_radius=0.023,
            location=(x, y, z),
            rotation=(pi / 2, 0, 0),
        )
        ring = bpy.context.object
        ring.name = f"Brass sight ring {label}"
        ring.data.materials.append(m["brass"])
        for f in ring.data.polygons:
            f.use_smooth = True
        rounded(
            f"Sighting cap {label}", (x, y, z + 0.153), (0.25, 0.22, 0.037), material
        )
        g.block(
            f"Top locator {label}", (x, y, z + 0.174), (0.095, 0.020, 0.003), m["mark"]
        )
        g.block(
            f"Top locator orthogonal {label}",
            (x, y, z + 0.175),
            (0.018, 0.098, 0.003),
            m["mark"],
        )
        rounded(
            f"Engraved station tag {label}",
            (x, y - 0.111, z - 0.255),
            (0.63, 0.038, 0.166),
            m["iron"],
        )
        sign(label, (x, y - 0.133, z - 0.255), 0.104, m["cream"], False)
        if role == 4:
            g.block(
                f"Plan tag {label}",
                (x + 0.56, y, z + 0.010),
                (0.87, 0.245, 0.03),
                m["iron"],
            )
            sign(label, (x + 0.56, y, z + 0.026), 0.155, m["cream"], True)
            marks[f"station.{letter}"] = (
                (x, y, z + 0.178),
                f"Top locator orthogonal {label}",
            )
        else:
            marks[f"station.{letter}"] = ((x, y, z), None)
    return marks


def planting(m: Palette, extra: bool) -> None:
    for i, (x, y) in enumerate(
        ((-4.63, -3.4), (4.53, -1.15), (-5.28, 7.05), (4.87, 10.1), (5.19, 13.38))
    ):
        cylinder("Pond-side planter", (x, y, -0.08), 0.39, 0.49, m["cedar"])
        for j in range(7 if extra else 4):
            angle = (2.14 * j + 0.43 * i) % (2 * pi)
            px, py = x + 0.104 * cos(angle), y + 0.104 * sin(angle)
            leaf = rounded(
                "Garden reed leaf",
                (px, py, 0.44 + (j % 3) * 0.06),
                (0.062, 0.024, 0.96 - 0.03 * (j % 4)),
                m["reed-leaf"],
            )
            leaf.rotation_euler = (0.28 * sin(angle), 0.45 * cos(angle), angle)
    for x, y in ((-3.6, -4.2), (3.57, 0.78), (-3.5, 10.08), (3.55, 12.15)):
        rounded("Birding bench seat", (x, y, 0.43), (0.54, 1.39, 0.082), m["fir"])
        for shift in (-0.49, 0.49):
            rounded(
                "Bench steel footing",
                (x, y + shift, 0.20),
                (0.41, 0.06, 0.42),
                m["iron"],
            )
        if extra:
            rounded(
                "Weathered field notebook",
                (x, y + 0.21, 0.493),
                (0.29, 0.19, 0.043),
                m["roof"],
            )
            cylinder(
                "Round spare lens cover",
                (x - 0.04, y - 0.16, 0.494),
                0.073,
                0.021,
                m["iron"],
            )
    if extra:
        for index, (x, y) in enumerate(
            (
                (-5.9, 1.9),
                (4.9, -4.9),
                (5.2, 3.0),
                (-5.2, -5.1),
                (6.0, 9.8),
                (6.4, 13.6),
                (-6.7, 11.9),
                (-5.2, 5.9),
            )
        ):
            for j in range(5):
                angle = 2.39 * j + 0.27 * index
                dx, dy = cos(angle), sin(angle)
                bunch = rounded(
                    "Wild grass beside rail",
                    (x + 0.10 * dx, y + 0.10 * dy, 0.02),
                    (0.058, 0.024, 0.68 + 0.12 * sin(j)),
                    m["grass"],
                )
                bunch.rotation_euler = (dy * 0.28, dx * 0.33, angle)
            rock = sphere(
                "Natural bank stone", (x + 0.23, y - 0.15, -0.247), 0.255, m["oxide"]
            )
            rock.scale = (1.5, 0.66, 0.53)
