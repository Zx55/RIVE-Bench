"""Shared material palette and ordinary furnishing of the connected flat."""

from typing import TypeAlias

import bpy

from spatial_benchmark.blender import geometry as g
from spatial_benchmark.blender import materials as m
from spatial_benchmark.dataset.cases.case_013_guest_flat_quilt.layout import HALL, SETUP

Material: TypeAlias = bpy.types.Material
Palette: TypeAlias = dict[str, Material]


def natural_colors() -> Palette:
    rgb = {
        "parquet": (0.44, 0.31, 0.19),
        "baseboard": (0.58, 0.54, 0.43),
        "plaster": (0.62, 0.53, 0.41),
        "sage": (0.39, 0.47, 0.41),
        "tile": (0.52, 0.49, 0.42),
        "board": (0.29, 0.14, 0.064),
        "brass": (0.53, 0.32, 0.12),
        "chrome": (0.37, 0.62, 0.75),
        "pull": (0.060, 0.025, 0.014),
        "cloth": (0.052, 0.24, 0.30),
        "gold": (0.62, 0.30, 0.07),
        "seam": (0.024, 0.105, 0.138),
        "patch": (0.53, 0.035, 0.039),
        "lining": (0.39, 0.30, 0.205),
        "cloth_stitch": (0.25, 0.183, 0.118),
        "lighttrim": (0.80, 0.63, 0.33),
        "chest": (0.25, 0.12, 0.046),
        "outer_tray": (0.08, 0.19, 0.24),
        "lip": (0.44, 0.24, 0.10),
        "slatA": (0.62, 0.36, 0.19),
        "slatB": (0.35, 0.16, 0.055),
        "slatC": (0.148, 0.31, 0.24),
        "slatD": (0.16, 0.31, 0.52),
        "rugleft": (0.054, 0.31, 0.33),
        "rugright": (0.52, 0.22, 0.066),
        "stripes": (0.76, 0.65, 0.39),
        "paper": (0.80, 0.72, 0.56),
        "ink": (0.033, 0.026, 0.022),
        "upholstery": (0.34, 0.39, 0.40),
        "basket": (0.34, 0.21, 0.082),
        "ivory": (0.82, 0.80, 0.69),
        "books": (0.35, 0.18, 0.22),
        "leaf": (0.12, 0.28, 0.12),
        "terracotta": (0.36, 0.17, 0.092),
        "black": (0.032, 0.027, 0.021),
    }
    colors = {
        name: g.material(name, value, shader="diffuse") for name, value in rgb.items()
    }
    colors["oak"] = m.wood_material()
    fabric = colors["lining"].node_tree
    weave = fabric.nodes.new("ShaderNodeTexNoise")
    weave.inputs["Scale"].default_value = 920
    weave.inputs["Roughness"].default_value = 0.82
    bump = fabric.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.23
    bump.inputs["Distance"].default_value = 0.0014
    fabric.links.new(weave.outputs["Fac"], bump.inputs["Height"])
    fabric.links.new(
        bump.outputs["Normal"], fabric.nodes.get("Diffuse BSDF").inputs["Normal"]
    )
    return colors


def area(
    name: str, position: tuple[float, float, float], strength: int, size: float
) -> None:
    light = bpy.data.lights.new(name, type="AREA")
    light.energy = strength
    light.shape = "DISK"
    light.size = size
    obj = bpy.data.objects.new(name, light)
    bpy.context.scene.collection.objects.link(obj)
    obj.location = position


def partitions(colors: Palette) -> None:
    g.block(
        "Continuous parquet", (2.6, 1.4, -0.05), (12.5, 14.5, 0.10), colors["parquet"]
    )
    corners = []
    panels = []
    for i in range(-10, 25):
        for j in range(-4, 7):
            x = i * 0.365
            y = j * 1.41 + 0.49 * (i % 3)
            offset = len(corners)
            corners.extend(
                (x + dx, y + dy, 0.006)
                for dx, dy in (
                    (-0.1795, -0.700),
                    (0.1795, -0.700),
                    (0.1795, 0.700),
                    (-0.1795, 0.700),
                )
            )
            panels.append(tuple(offset + k for k in range(4)))
    grain = bpy.data.meshes.new("Fitted parquet slats")
    grain.from_pydata(corners, [], panels)
    grain.update()
    pattern = bpy.data.objects.new("Staggered parquet", grain)
    bpy.context.scene.collection.objects.link(pattern)
    pattern.data.materials.append(colors["oak"])
    g.block("Rear party wall", (2.7, 7.22, 1.42), (12.0, 0.18, 2.84), colors["plaster"])
    g.block("Flat outer wall", (-3.2, 1.8, 1.42), (0.18, 11.0, 2.84), colors["plaster"])
    g.block(
        "Bedroom north partition", (2.95, 5.6, 1.41), (0.18, 2.85, 2.82), colors["sage"]
    )
    g.block(
        "Bedroom threshold floor",
        (2.94, 3.15, 0.010),
        (0.18, 1.57, 0.022),
        colors["baseboard"],
    )
    g.block(
        "Bedroom south partition",
        (2.95, 0.71, 1.41),
        (0.18, 3.31, 2.82),
        colors["plaster"],
    )
    g.block(
        "Transom to craft room", (2.95, 3.15, 2.55), (0.18, 1.58, 0.54), colors["sage"]
    )
    for x in (3.84, 8.0):
        g.block(
            f"Laundry wall return {x}",
            (x, 1.24, 1.21),
            (1.28, 0.18, 2.42),
            colors["sage"],
        )
    g.block(
        "Laundry lintel", (5.6, 1.24, 2.36), (2.26, 0.18, 0.37), colors["baseboard"]
    )
    for y in (-4.15, 0.44):
        g.block(
            f"Linen hall moulding {y}",
            (-2.73, y, 0.10),
            (0.13, 3.91, 0.17),
            colors["baseboard"],
        )
    for x in (-2.65, 0, 2.65):
        g.block(
            f"Linen bay stile {x}",
            (x, -1.42, 0.93),
            (0.125, 0.21, 1.86),
            colors["baseboard"],
        )
    g.block(
        "Linen bay framing", (0, -1.30, 1.45), (5.50, 0.17, 0.27), colors["baseboard"]
    )
    g.block("Linen bay back wall", (0, -0.62, 1.40), (5.47, 0.16, 2.80), colors["sage"])


def cylinder(
    name: str,
    at: tuple[float, float, float],
    radius: float,
    depth: float,
    mat: Material,
) -> bpy.types.Object:
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=24, radius=radius, depth=depth, location=at
    )
    result = bpy.context.object
    result.name = name
    result.data.materials.append(mat)
    return result


def plant(at: tuple[float, float], colors: Palette) -> None:
    x, y = at
    cylinder("Terracotta planter", (x, y, 0.15), 0.14, 0.30, colors["terracotta"])
    for dx, dy, z in (
        (0.06, 0.08, 0.37),
        (-0.08, 0.06, 0.40),
        (0.01, -0.08, 0.46),
        (0.08, -0.02, 0.36),
        (0, 0.02, 0.57),
    ):
        bpy.ops.mesh.primitive_uv_sphere_add(
            segments=12, ring_count=6, radius=1, location=(x + dx, y + dy, z)
        )
        leaf = bpy.context.object
        leaf.name = "Aspidistra leaf"
        leaf.scale = (0.09, 0.045, 0.19)
        leaf.rotation_euler = (dy * 5, dx * 4, dx * 8)
        leaf.data.materials.append(colors["leaf"])


def furnishing(c: Palette, clutter: bool) -> None:
    bx, by, _ = SETUP[1]
    g.block("Daybed frame", (bx - 2.24, by + 0.35, 0.20), (0.91, 2.43, 0.34), c["oak"])
    g.block(
        "Linen daybed mattress",
        (bx - 2.24, by + 0.35, 0.44),
        (0.89, 2.31, 0.22),
        c["ivory"],
    )
    g.block(
        "Daybed blue throw",
        (bx - 2.24, by - 0.13, 0.57),
        (0.91, 1.12, 0.08),
        c["upholstery"],
    )
    g.block(
        "Daybed pillow", (bx - 2.24, by + 1.13, 0.66), (0.56, 0.49, 0.20), c["paper"]
    )
    g.block("Bedside table", (bx + 1.75, by + 1.45, 0.37), (0.62, 0.62, 0.72), c["oak"])
    cx, cy, _ = SETUP[2]
    g.block("Craft drawers", (cx - 1.90, cy + 0.52, 0.42), (0.55, 1.12, 0.84), c["oak"])
    g.block(
        "Craft stool", (cx + 1.86, cy + 0.33, 0.33), (0.39, 0.43, 0.66), c["upholstery"]
    )
    lx, ly, _ = SETUP[3]
    g.block("Laundry tile inset", (lx, ly, 0.019), (4.1, 4.34, 0.018), c["tile"])
    g.block(
        "Laundry cabinet", (lx - 0.28, ly - 1.90, 0.47), (1.65, 0.50, 0.94), c["ivory"]
    )
    g.block(
        "Laundry worktop", (lx - 0.28, ly - 1.90, 0.99), (1.79, 0.57, 0.10), c["oak"]
    )
    cylinder(
        "Lidded wicker hamper", (lx - 1.93, ly + 0.62, 0.36), 0.31, 0.72, c["basket"]
    )
    hx, hy = HALL
    plant((hx - 2.18, hy - 0.28), c)
    plant((hx + 2.22, hy - 0.11), c)
    if clutter:
        g.block(
            "Folded towel",
            (bx + 1.75, by + 1.45, 0.755),
            (0.28, 0.35, 0.07),
            c["upholstery"],
        )
        g.block(
            "Sewing book", (cx - 1.88, cy + 0.44, 0.87), (0.26, 0.33, 0.05), c["books"]
        )
        g.block(
            "Craft sewing basket",
            (cx - 1.90, cy - 0.70, 0.37),
            (0.43, 0.35, 0.35),
            c["basket"],
        )
        g.block(
            "Craft wire notions case",
            (cx - 1.90, cy + 1.30, 0.39),
            (0.32, 0.36, 0.30),
            c["ivory"],
        )
        g.block(
            "Laundry bottle",
            (lx - 0.74, ly - 1.89, 1.19),
            (0.11, 0.13, 0.29),
            c["rugleft"],
        )
        g.block(
            "Laundry soap tin",
            (lx + 0.36, ly - 1.89, 1.107),
            (0.13, 0.19, 0.10),
            c["books"],
        )
        g.block(
            "Stack of towels",
            (lx - 0.23, ly - 1.9, 1.09),
            (0.46, 0.30, 0.14),
            c["ivory"],
        )
        plant((cx + 1.74, cy - 0.84), c)
        g.block(
            "Hall storage basket",
            (hx - 2.05, hy - 1.05, 0.27),
            (0.54, 0.46, 0.54),
            c["basket"],
        )
        for dx in (-0.15, 0.15):
            g.block(
                "House slipper",
                (hx + 2.09 + dx, hy - 1.05, 0.051),
                (0.16, 0.31, 0.09),
                c["upholstery"],
            )
