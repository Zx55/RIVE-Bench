"""Native pool, dielectric interface, calibrated staffs and open aperture meshes."""

from math import atan2, cos, pi, sin

import bpy

from spatial_benchmark.blender import geometry as g
from spatial_benchmark.blender.objects import cylinder
from spatial_benchmark.dataset.cases.case_036_pond_grating.layout import (
    APERTURE_HALF_X,
    APERTURE_HALF_Y,
    BASIN_X,
    BASIN_Y,
    DEPTH_Y,
    DISK_RADIUS,
    INDEX,
    LABEL_SCALE,
    MARKER_Y_MM,
    RAIL_Y,
    SQUARE,
    STAFF_X,
    Pond,
    Point,
)

Material = bpy.types.Material
Obj = bpy.types.Object
RGB = tuple[int, int, int]


def linear(rgb: RGB) -> tuple[float, float, float]:
    return tuple(
        ((v / 255 + 0.055) / 1.055) ** 2.4 if v > 10 else v / 3294.6 for v in rgb
    )


def palette() -> dict[str, Material]:
    surveyed = {
        "red": (190, 49, 70),
        "marker": (249, 206, 45),
        "center": (101, 85, 32),
        "pool": (48, 99, 103),
        "blue": (56, 141, 212),
        "bronze": (180, 83, 40),
        "orange": (240, 124, 40),
        "green": (49, 166, 102),
        "dark": (40, 51, 55),
        "tick": (84, 57, 117),
        "ink": (36, 47, 43),
        "staff": (228, 221, 194),
        "shield": (42, 67, 73),
    }
    materials = {key: g.material(key, linear(rgb)) for key, rgb in surveyed.items()}
    structural = {
        "bank": (161, 175, 166),
        "paint": (202, 214, 198),
        "rail": (106, 129, 129),
        "steel": (125, 147, 146),
        "trim": (168, 155, 113),
        "tube": (97, 128, 129),
        "gauge": (110, 165, 172),
        "stone": (173, 171, 150),
        "wood": (153, 115, 87),
        "leaf": (63, 112, 77),
    }
    materials.update(
        {
            key: g.material(key, linear(rgb), shader="diffuse")
            for key, rgb in structural.items()
        }
    )
    return materials


def draw_text(
    name: str,
    text: str,
    position: Point,
    size: float,
    color: Material,
    *,
    front: bool = False,
) -> Obj:
    data = bpy.data.curves.new(name, "FONT")
    data.body = text
    data.size = size
    data.align_x = "CENTER"
    data.align_y = "CENTER"
    item = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(item)
    item.location = position
    item.rotation_euler.x = pi / 2 if front else 0
    item.data.materials.append(color)
    return item


def mesh(
    name: str, points: list[Point], faces: list[tuple[int, ...]], surface: Material
) -> Obj:
    data = bpy.data.meshes.new(name)
    data.from_pydata(points, [], faces)
    data.update()
    item = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(item)
    item.data.materials.append(surface)
    return item


def water(depth: float) -> Obj:
    mat = bpy.data.materials.new("Clear pond dielectric")
    mat.use_nodes = True
    tree = mat.node_tree
    tree.nodes.clear()
    glass = tree.nodes.new("ShaderNodeBsdfRefraction")
    glass.inputs["Color"].default_value = (1, 1, 1, 1)
    glass.inputs["Roughness"].default_value = 0
    glass.inputs["IOR"].default_value = float(INDEX)
    output = tree.nodes.new("ShaderNodeOutputMaterial")
    tree.links.new(glass.outputs[0], output.inputs["Surface"])

    # A closed prism has an optically clear, level top boundary at zero.
    length, width = BASIN_X[1] - BASIN_X[0], BASIN_Y[1] - BASIN_Y[0]
    height = depth + 0.03
    return g.block(
        "Water dielectric prism",
        ((BASIN_X[0] + BASIN_X[1]) / 2, 0, -height / 2),
        (length, width, height),
        mat,
    )


def floor_and_disk(world: Pond, m: dict[str, Material]) -> Obj:
    x, y, z = float(world.disk_x), -MARKER_Y_MM / LABEL_SCALE, -float(world.depth)
    (xl, xh), (yl, yh) = BASIN_X, BASIN_Y
    core = [(i * 2 * pi / 64) for i in range(64)]
    cardinal = [(atan2(v - y, u - x) % (2 * pi)) for u in (xl, xh) for v in (yl, yh)]
    frames = sorted(set(core + cardinal))
    interior = [(x + DISK_RADIUS * cos(a), y + DISK_RADIUS * sin(a), z) for a in frames]
    exterior = []
    for a in frames:
        dx, dy = cos(a), sin(a)
        hit_x = ((xh - x if dx > 0 else xl - x) / dx) if abs(dx) > 1e-10 else 100
        hit_y = ((yh - y if dy > 0 else yl - y) / dy) if abs(dy) > 1e-10 else 100
        t = min(hit_x, hit_y)
        exterior.append((x + t * dx, y + t * dy, z))
    count = len(frames)
    faces = [
        (i, (i + 1) % count, (i + 1) % count + count, i + count) for i in range(count)
    ]
    mesh("Flat pond floor", exterior + interior, faces, m["pool"])

    core = [(x + 0.031 * cos(a), y + 0.031 * sin(a), z) for a in frames]
    mesh("Inset disk center", core, [tuple(range(count))], m["center"])
    return mesh("Inset yellow disk", interior + core, faces, m["marker"])


def basin(world: Pond, m: dict[str, Material], wet: bool) -> Obj:
    disk = floor_and_disk(world, m)
    if wet:
        water(float(world.depth))
    length, width = BASIN_X[1] - BASIN_X[0], BASIN_Y[1] - BASIN_Y[0]
    center = (BASIN_X[0] + BASIN_X[1]) / 2
    for side in (-1, 1):
        g.block(
            "Stone longitudinal coping",
            (center, side * (width / 2 + 0.17), -0.095),
            (length, 0.34, 0.19),
            m["bank"],
        )
    for x in (BASIN_X[0] - 0.17, BASIN_X[1] + 0.17):
        g.block(
            "Stone return coping", (x, 0, -0.095), (0.34, width + 0.68, 0.19), m["bank"]
        )
    return disk


def spars(m: dict[str, Material]) -> None:
    for y in (-SQUARE / 2, SQUARE / 2):
        g.block(
            "Physical floating spar",
            (SQUARE / 2, y, -0.008),
            (3.16, 0.036, 0.015),
            m["steel"],
        )
        g.block(
            "Spar flotation shoe", (0.18, y, -0.034), (0.38, 0.14, 0.045), m["rail"]
        )
        g.block(
            "Spar flotation shoe", (2.82, y, -0.034), (0.38, 0.14, 0.045), m["rail"]
        )
        for x in (0, SQUARE):
            cylinder("Red survey float center", (x, y, 0.0025), 0.059, 0.005, m["red"])
    g.block(
        "Floating axis plaque", (-0.42, -0.94, -0.003), (1.70, 0.48, 0.008), m["dark"]
    )
    draw_text(
        "Signed wet axis", "ORANGE END  >", (-0.42, -0.94, 0.004), 0.134, m["staff"]
    )


def gauge(world: Pond, m: dict[str, Material]) -> None:
    depth = float(world.depth)
    y = DEPTH_Y
    g.block(
        "Grounded depth station backdrop",
        (0, y + 0.22, -0.97),
        (4.32, 0.28, 3.16),
        m["bank"],
    )
    g.block(
        "Depth station enamel plaque",
        (0.05, y + 0.016, -0.98),
        (2.99, 0.11, 2.90),
        m["paint"],
    )
    g.block(
        "Square-section plumb sight tube",
        (0.0, y - 0.061, -0.965),
        (0.64, 0.074, 2.27),
        m["tube"],
    )
    g.block(
        "Sight column water representation",
        (0.0, y - 0.102, -depth / 2),
        (0.50, 0.020, depth),
        m["gauge"],
    )
    g.block(
        "Blue waterline indicator", (0, y - 0.117, 0), (0.62, 0.013, 0.038), m["blue"]
    )
    g.block(
        "Bronze floor datum", (0, y - 0.117, -depth), (0.62, 0.013, 0.038), m["bronze"]
    )
    g.block(
        "Adjacent vertical metre rule",
        (STAFF_X, y - 0.111, -0.77),
        (0.31, 0.017, 1.20),
        m["staff"],
    )
    for i in range(11):
        z = -1.27 + i / 10
        length = 0.247 if i in (0, 10) else 0.135
        g.block(
            "One metre gauge ticks",
            (STAFF_X - 0.12 + length / 2, y - 0.125, z),
            (length, 0.011, 0.016),
            m["tick"],
        )
    draw_text(
        "Depth title",
        "POND DEPTH STAFF",
        (0.02, y - 0.054, 0.333),
        0.127,
        m["ink"],
        front=True,
    )
    draw_text(
        "Water label", "WATER", (-0.69, y - 0.064, 0), 0.087, m["ink"], front=True
    )
    draw_text(
        "Floor label", "FLOOR", (-0.69, y - 0.064, -depth), 0.087, m["ink"], front=True
    )
    draw_text(
        "Depth ruler legend",
        "1 m",
        (1.52, y - 0.066, -0.79),
        0.093,
        m["ink"],
        front=True,
    )


def rail(world: Pond, m: dict[str, Material]) -> None:
    y = RAIL_Y
    g.block(
        "Rail station coping bench", (0.79, y, -0.095), (3.64, 2.42, 0.19), m["bank"]
    )
    g.block(
        "Brushed steel fixed guide",
        (0.83, y - 0.05, 0.022),
        (2.64, 0.37, 0.043),
        m["rail"],
    )
    g.block(
        "Fixed guide central ridge",
        (0.83, y - 0.05, 0.052),
        (2.59, 0.041, 0.018),
        m["steel"],
    )
    for x, name, paint in (
        (0.0, "PARKED", "green"),
        (world.throw_mm / LABEL_SCALE, "SERVICE", "orange"),
    ):
        g.block(
            f"Mechanical {name.lower()} stop",
            (x, y - 0.05, 0.079),
            (0.053, 0.284, 0.091),
            m[paint],
        )
        draw_text(f"{name} label", name, (x, y - 0.37, 0.002), 0.057, m["ink"])
    ruler_y = y - 0.62
    g.block(
        "Fixed metre stop rule",
        (0.55, ruler_y, 0.005),
        (1.49, 0.258, 0.010),
        m["staff"],
    )
    for i in range(14):
        x = i / 10
        z = 0.015
        length = 0.124 if i in (0, 10) else 0.066
        g.block(
            "Rule tick",
            (x, ruler_y + 0.092 - length / 2, z),
            (0.012 if i in (0, 10) else 0.007, length, 0.009),
            m["tick"],
        )
    for x, label in [(0.0, "0"), (1.0, "1 m")]:
        draw_text("Rule label", label, (x, ruler_y - 0.087, 0.016), 0.051, m["ink"])
    draw_text(
        "Rail title",
        "ACCESS GRATING  /  STOP RAIL",
        (0.80, y + 0.61, 0.005),
        0.115,
        m["ink"],
    )


def grating(world: Pond, m: dict[str, Material]) -> None:
    half = APERTURE_HALF_X / LABEL_SCALE
    width = APERTURE_HALF_Y / LABEL_SCALE
    cy = -MARKER_Y_MM / LABEL_SCALE
    x0, x1 = 1.46, 4.57
    y0, y1 = cy - width, cy + width
    limits = [
        (n / LABEL_SCALE - half, n / LABEL_SCALE + half)
        for n in sorted(world.parked_x_mm)
    ]
    for a, b in zip(
        [x0, *(c[1] for c in limits)], [*(c[0] for c in limits), x1], strict=True
    ):
        g.block(
            "Real divider between apertures",
            ((a + b) / 2, cy, 0.16),
            (b - a, 2 * width, 0.062),
            m["steel"],
        )
    for v, thickness in ((y1 + 0.12, 0.24), (y0 - 0.185, 0.37)):
        g.block(
            "Fixed carriage side member",
            ((x0 + x1) / 2, v, 0.16),
            (x1 - x0, thickness, 0.062),
            m["rail"],
        )
    for letter, n in zip("ABCD", world.parked_x_mm, strict=True):
        x = n / LABEL_SCALE
        g.block(
            "Lettered access plaque",
            (x, y0 - 0.183, 0.20),
            (0.276, 0.174, 0.02),
            m["staff"],
        )
        draw_text(
            f"Hatch label {letter}", letter, (x, y0 - 0.183, 0.211), 0.14, m["ink"]
        )
    for y in (-1.95, 1.95):
        g.block(
            "Outboard guide runner", (3.62, y, 0.15), (4.47, 0.087, 0.08), m["rail"]
        )
    for x in (x0 + 0.061, x1 - 0.047):
        g.block("Carriage cross arm", (x, 0.0, 0.146), (0.06, 3.96, 0.077), m["rail"])
    g.block(
        "Opaque floor survey screen",
        (3.0, -0.20, 0.055),
        (3.26, 1.01, 0.022),
        m["shield"],
    )
    for x in (0.0, float(SQUARE)):
        for y in (-SQUARE / 2, SQUARE / 2):
            cylinder(
                "Plan registry red survey mark", (x, y, 0.015), 0.059, 0.015, m["red"]
            )
    g.block(
        "Stable orientation plaque",
        (-0.55, -1.86, 0.085),
        (0.81, 0.22, 0.016),
        m["dark"],
    )
    draw_text(
        "Signed plan axis", "ORANGE END  >", (-0.55, -1.86, 0.096), 0.079, m["staff"]
    )


def dress(m: dict[str, Material], role: int) -> None:
    if role == 1:
        for x, y, size in [
            (-0.91, 1.74, 0.14),
            (-0.48, 1.81, 0.08),
            (4.65, -1.79, 0.12),
        ]:
            cylinder("Floating pond leaf", (x, y, 0.003), size, 0.012, m["leaf"])
    if role == 2:
        for x in (-2.0, 1.98):
            g.block(
                "Folded hose cabinet flank",
                (x, DEPTH_Y + 0.03, -0.96),
                (0.20, 0.20, 2.83),
                m["wood"],
            )
    if role == 3:
        g.block(
            "Service bench ruler cradle",
            (2.33, RAIL_Y + 0.7, 0.057),
            (0.27, 0.41, 0.114),
            m["wood"],
        )
    if role == 4:
        for x, y in [(-0.87, 2.15), (5.35, 1.83)]:
            g.block(
                "Pond bank planting trough",
                (x, y, 0.13),
                (0.38, 0.38, 0.26),
                m["stone"],
            )
            cylinder("Low planting rosette", (x, y, 0.279), 0.115, 0.10, m["leaf"])
