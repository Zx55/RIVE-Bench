"""Physical optical fixtures, registration marks, and florist-workshop dressing."""

from math import atan2, pi
from pathlib import Path

import bpy
from mathutils import Vector

from spatial_benchmark.blender import geometry as g
from spatial_benchmark.blender.objects import cube, cylinder
from spatial_benchmark.dataset.cases.case_007_watering_wand.layout import (
    FOCAL,
    GRID_TICKS,
    OPT_SIZE,
    RING_IDS,
    Hood,
    V3,
    World,
)

Object = bpy.types.Object
Material = bpy.types.Material
Color = tuple[float, float, float]
Materials = dict[str, Material]
FONT = Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")
MARK_COLORS: dict[str, Color] = {
    "foot": (0.64, 0.22, 0.040),
    "aim": (0.034, 0.18, 0.52),
    "mirror line": (0.021, 0.35, 0.29),
    "grid lower": (0.38, 0.040, 0.105),
    "grid upper": (0.63, 0.061, 0.153),
    "gauge low": (0.028, 0.30, 0.39),
    "gauge high": (0.051, 0.55, 0.54),
    "eye A": (0.33, 0.10, 0.035),
    "eye B": (0.15, 0.13, 0.49),
    "eye C": (0.11, 0.39, 0.065),
    "eye D": (0.45, 0.115, 0.265),
    "tick": (0.82, 0.72, 0.55),
}


def palette() -> Materials:
    mats = {name: g.material(name, col) for name, col in MARK_COLORS.items()}
    tones = {
        "stone": (0.62, 0.555, 0.443),
        "grout": (0.39, 0.33, 0.265),
        "ink": (0.095, 0.078, 0.055),
        "label": (0.72, 0.64, 0.46),
        "dark green": (0.040, 0.070, 0.050),
        "hood": (0.041, 0.056, 0.045),
        "rim": (0.26, 0.267, 0.215),
        "face": (0.045, 0.074, 0.057),
        "metal": (0.29, 0.31, 0.27),
        "oak": (0.38, 0.245, 0.115),
        "jade": (0.15, 0.31, 0.18),
        "leaf": (0.18, 0.32, 0.082),
        "sage": (0.13, 0.21, 0.12),
        "terracotta": (0.47, 0.18, 0.077),
    }
    mats.update({name: g.material(name, color) for name, color in tones.items()})
    mats["mirror"] = g.material("First surface", (1, 1, 1), shader="mirror")
    mats["ceramic"] = g.material("Violet satin ceramic", (0.55, 0.10, 0.72))
    tree = mats["ceramic"].node_tree
    facing = tree.nodes.new("ShaderNodeLayerWeight")
    ramp = tree.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.22, 0.028, 0.39, 1)
    ramp.color_ramp.elements[1].color = (0.64, 0.19, 0.76, 1)
    tree.links.new(facing.outputs["Facing"], ramp.inputs["Fac"])
    tree.links.new(ramp.outputs["Color"], tree.nodes.get("Emission").inputs["Color"])
    return mats


def text(
    name: str, at: V3, size: float, mat: Material, elevation: bool = False
) -> Object:
    curve = bpy.data.curves.new(name, "FONT")
    curve.body = name
    curve.font = bpy.data.fonts.load(str(FONT), check_existing=True)
    curve.size = size
    curve.align_x = "CENTER"
    curve.align_y = "CENTER"
    curve.materials.append(mat)
    obj = bpy.data.objects.new(name, curve)
    bpy.context.collection.objects.link(obj)
    obj.location = at
    if elevation:
        obj.rotation_euler.x = pi / 2
    return obj


def coving(name: str, at: V3, sizes: V3, mat: Material, turn: float = 0) -> Object:
    obj = cube(name, at, sizes, mat, bevel=0)
    obj.rotation_euler.z = turn
    return obj


def sphere(name: str, at: V3, size: float, mat: Material) -> Object:
    bpy.ops.mesh.primitive_uv_sphere_add(
        segments=64, ring_count=32, radius=size, location=at
    )
    obj = bpy.context.object
    obj.name = name
    obj.data.materials.append(mat)
    for poly in obj.data.polygons:
        poly.use_smooth = True
    return obj


def plane(name: str, vertices: list[V3], mat: Material) -> Object:
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(vertices, [], [(0, 1, 2, 3)])
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(mat)
    return obj


def image_plane_at(hood: Hood, offset: float, height: float) -> V3:
    fx, fy = hood.forward()
    virtual = (fx + offset * fy, fy - offset * fx)
    t = (hood.plane - hood.center[hood.axis]) / virtual[hood.axis]
    return (
        hood.center[0] + t * virtual[0],
        hood.center[1] + t * virtual[1],
        hood.camera()[2] + t * height,
    )


def mirror(
    role: int,
    hood: Hood,
    mats: Materials,
    covered: bool = False,
    concealed: bool = False,
) -> tuple[float, float, float]:
    size_x, _ = OPT_SIZE
    half_width = (size_x / 2 - 45) / FOCAL[role]
    left = image_plane_at(hood, -half_width, 0)
    right = image_plane_at(hood, half_width, 0)
    width = (Vector(left) - Vector(right)).length
    normal_distance = abs(hood.plane - hood.center[hood.axis])
    half_z = 0.15 * normal_distance
    z0, z1 = hood.camera()[2] - half_z, hood.camera()[2] + half_z
    side = 1 - hood.axis
    lateral = sorted((left[side], right[side]))
    col = (left[side] + right[side]) / 2
    thickness = 0.005 * normal_distance
    frame_width = 0.024 * normal_distance
    x, y = (col, hood.plane) if hood.axis == 1 else (hood.plane, col)
    sx, sy = (
        (width + 2 * frame_width, thickness)
        if hood.axis == 1
        else (thickness, width + 2 * frame_width)
    )
    back_x, back_y = (x, y + thickness) if hood.axis == 1 else (x + thickness, y)
    coving(
        f"Mirror {role + 1} brushed housing",
        (back_x, back_y, (z0 + z1) / 2),
        (sx, sy, z1 - z0 + frame_width / 3),
        mats["face" if concealed else "rim"],
    )
    vertices = [
        (left[0], left[1], z0),
        (right[0], right[1], z0),
        (right[0], right[1], z1),
        (left[0], left[1], z1),
    ]
    name = f"Mirror {role + 1} {'opaque cover' if covered else 'reflecting face'}"
    plane(name, vertices, mats["face"] if covered or concealed else mats["mirror"])
    return lateral[0], lateral[1], z1


def layout_hood(hood: Hood, role: int, mats: Materials) -> None:
    lead = 0.65
    fx, fy = hood.forward()
    cx, cy, cz = hood.camera()
    yaw = atan2(-fx, fy)
    pixels_x, pixels_y = OPT_SIZE
    focal = FOCAL[role]
    dx, dz = lead * pixels_x / focal, lead * pixels_y / focal

    def part(name: str, u: float, v: float, x: float, z: float, mat: Material) -> None:
        point = (cx + lead * fx + u * fy, cy + lead * fy - u * fx, cz + v)
        coving(name, point, (x, 0.004, z), mat, yaw)

    for sign in (-1, 1):
        part("Hood upright", sign * dx / 2, 0, dx * 0.053, dz * 1.08, mats["hood"])
        part("Hood lintel", 0, sign * dz / 2, dx, dz * 0.044, mats["hood"])
        part(
            "Physical reticle lateral",
            sign * lead * 0.05,
            0,
            lead * 5 / focal,
            lead * 31 / focal,
            mats["tick"],
        )
        part(
            "Physical reticle elevation",
            0,
            sign * lead * 0.05,
            lead * 31 / focal,
            lead * 5 / focal,
            mats["tick"],
        )
    part(
        "Physical reticle center cross horizontal",
        0,
        0,
        lead * 17 / focal,
        lead * 3 / focal,
        mats["tick"],
    )
    part(
        "Physical reticle center cross vertical",
        0,
        0,
        lead * 3 / focal,
        lead * 17 / focal,
        mats["tick"],
    )


def clasp(world: World, mats: Materials) -> None:
    x, y, z = world.tag
    r = world.radius
    sphere("Violet ceramic clasp", (x, y, z), r, mats["ceramic"])
    cylinder(
        "Wand socket collar", (x, y, z + 0.95 * r), r * 0.31, r * 0.43, mats["metal"]
    )
    top = 4.35
    low = z + 1.05 * r
    cylinder(
        "Wand suspension wire",
        (x, y, (top + low) / 2),
        r * 0.048,
        top - low,
        mats["dark green"],
    )


def survey_floor(
    role: int, world: World, mats: Materials, dressed: bool
) -> dict[str, V3]:
    floor = (-0.3, 2.8, -0.06)
    coving("Survey floor", floor, (24, 18, 0.12), mats["stone"])
    for i in range(-8, 14):
        coving(
            "One metre floor column", (i, 2.8, 0.002), (0.016, 18, 0.004), mats["grout"]
        )
    for j in range(-5, 12):
        coving(
            "One metre floor row", (-0.3, j, 0.004), (24, 0.016, 0.004), mats["grout"]
        )

    max_y = 8.84 if role == 3 else 4.34
    left = -2.19 if role == 3 else 5.97
    for i in range(-3, 12):
        text(f"X{i}", (i + 0.14, max_y, 0.014), 0.25, mats["ink"])
    for j in range(-3, 11):
        text(f"Y{j}", (left + 0.12, j + 0.13, 0.014), 0.25, mats["ink"])

    keys = {}
    for name, xy in zip(
        ("grid lower", "grid upper"), GRID_TICKS[role - 3], strict=True
    ):
        x, y = xy
        cylinder(name, (x, y, 0.026), 0.08 if role == 3 else 0.043, 0.025, mats[name])
        keys[name] = (x, y, 0.039)

    hood = world.hoods[role - 3]
    lo, hi, mirror_top = mirror(role - 3, hood, mats)
    mid = (lo + hi) / 2
    # The stand has a top survey trim exactly over the vertical first surface.
    plate = (
        (mid, hood.plane, mirror_top + 0.006)
        if hood.axis == 1
        else (hood.plane, mid, mirror_top + 0.006)
    )
    dim = (hi - lo, 0.025, 0.008) if hood.axis == 1 else (0.025, hi - lo, 0.008)
    coving("First-surface survey stripe", plate, dim, mats["mirror line"])
    keys["mirror line"] = (plate[0], plate[1], plate[2] + 0.004)

    strip = g.segment(
        hood.center, hood.witness, 0.022, 0.028 if role == 3 else 0.018, mats["oak"]
    )
    strip.name = "Physical forward sightline"
    for name, point, radius in (
        ("foot", hood.center, 0.12 if role == 3 else 0.064),
        ("aim", hood.witness, 0.10 if role == 3 else 0.059),
    ):
        x, y = point
        cylinder(name, (x, y, 0.055), radius, 0.04, mats[name])
        keys[name] = (x, y, 0.075)
        text(
            "HOOD" if name == "foot" else "AIM STUD",
            (x + (0.58 if role == 3 else 0.30), y + 0.14, 0.019),
            0.23 if role == 3 else 0.115,
            mats["ink"],
        )

    name, offset = (
        ("IVY BAY", (-0.1, 0.3, 0.03))
        if role == 3
        else ("FERN BAY", (7.05, 3.87, 0.03))
    )
    text(name, offset, 0.34 if role == 3 else 0.17, mats["dark green"])
    if dressed:
        dress_survey(role, mats)
    return keys


def dress_survey(role: int, mats: Materials) -> None:
    if role == 3:
        stations = ((-1.12, 1.84), (5.45, 2.27), (4.62, 6.15), (5.2, -0.90))
        bench_size = (0.75, 1.15, 0.75)
        radius = 0.16
    else:
        stations = ((6.55, 2.30), (7.98, 3.21), (7.07, 4.08))
        bench_size = (0.24, 0.48, 0.75)
        radius = 0.08
    for i, (x, y) in enumerate(stations):
        cube("Florist oak bench", (x, y, 0.38), bench_size, mats["oak"], bevel=0.024)
        cylinder(
            "Aged terracotta pot",
            (x, y, 0.82),
            radius,
            radius * 1.2,
            mats["terracotta"],
        )
        for dx, dy in ((-0.61, 0.48), (0.38, 0.71), (0.23, -0.46)):
            leaf = sphere(
                "Satin leafy cuttings",
                (x + dx * radius, y + dy * radius, 0.89),
                radius * 0.8,
                mats["leaf"] if i % 2 else mats["sage"],
            )
            leaf.scale = (0.80, 0.53, 0.68)


def eye_rack(world: World, mats: Materials, surveyed: bool) -> dict[str, V3]:
    marks = {}
    for letter, (x, y, z) in zip(RING_IDS, world.sockets, strict=True):
        top = 4.18
        cylinder(
            f"Eye {letter} isolated suspension",
            (x, y, (z + top) / 2),
            0.019,
            top - z,
            mats["metal"],
        )
        if not surveyed:
            obj = sphere(
                f"Eye {letter} physical end", (x, y, z), 0.031, mats[f"eye {letter}"]
            )
            obj.scale.z = 0.55
            continue

        coving(
            f"Eye {letter} embossed block",
            (x, y, z),
            (0.145, 0.055, 0.138),
            mats["label"],
        )
        circle = cylinder(
            f"eye {letter}", (x, y - 0.032, z), 0.032, 0.012, mats[f"eye {letter}"]
        )
        circle.rotation_euler.x = pi / 2
        text(
            f"{letter} · Y{y:g}",
            (x + 0.21, y - 0.045, z),
            0.115,
            mats["ink"],
            elevation=True,
        )
        marks[f"eye {letter}"] = (x, y - 0.038, z)
    return marks


def rack_survey(world: World, mats: Materials, dressed: bool) -> dict[str, V3]:
    coving("Enamel survey backing", (4.0, 7.08, 2.45), (6.9, 0.13, 5.2), mats["stone"])
    for x in range(1, 8):
        coving("Rack X division", (x, 7.002, 2.48), (0.009, 0.013, 5), mats["grout"])
        text(f"X{x}", (x + 0.09, 6.985, 4.22), 0.13, mats["ink"], elevation=True)
    for z in range(5):
        coving(
            "Rack elevation division",
            (4.0, 6.999, z),
            (7.0, 0.015, 0.009),
            mats["grout"],
        )
        text(f"Z{z}", (1.92, 6.985, z + 0.09), 0.11, mats["ink"], elevation=True)

    marks = eye_rack(world, mats, True)
    for name, (x, z) in zip(("grid lower", "grid upper"), GRID_TICKS[2], strict=True):
        grid = cylinder(name, (x, 6.973, z), 0.037, 0.012, mats[name])
        grid.rotation_euler.x = pi / 2
        marks[name] = (x, 6.967, z)

    x, y, lo = 6.02, 6.11, 0.72
    hi = lo + world.tether
    coving(
        "Physical tether limit gauge",
        (x, y, (lo + hi) / 2),
        (0.05, 0.056, hi - lo),
        mats["metal"],
    )
    for name, z in (("gauge low", lo), ("gauge high", hi)):
        marker = cylinder(name, (x, y - 0.034, z), 0.036, 0.012, mats[name])
        marker.rotation_euler.x = pi / 2
        marks[name] = (x, y - 0.04, z)
    text(
        "TETHER GAUGE",
        (x - 0.22, y - 0.04, hi + 0.14),
        0.085,
        mats["ink"],
        elevation=True,
    )
    text("SERVICE EYES", (2.37, 6.90, 0.35), 0.15, mats["ink"], elevation=True)
    if dressed:
        for x, y in ((2.2, 6.4), (5.65, 6.5)):
            cylinder(
                "Dried stems container", (x, y, 0.33), 0.125, 0.26, mats["terracotta"]
            )
    return marks
