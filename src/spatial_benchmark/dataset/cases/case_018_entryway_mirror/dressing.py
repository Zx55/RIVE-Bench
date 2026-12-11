"""The fixed everyday prop layer for the matched entryway comparison."""

from math import pi

import bpy

from spatial_benchmark.blender import geometry
from spatial_benchmark.blender.objects import cube, cylinder


def cord(
    name: str,
    path: tuple[tuple[float, float, float], ...],
    thickness: float,
    material: bpy.types.Material,
) -> None:
    curve = bpy.data.curves.new(name, "CURVE")
    curve.dimensions = "3D"
    curve.bevel_depth = thickness
    curve.bevel_resolution = 3
    spline = curve.splines.new("BEZIER")
    spline.bezier_points.add(len(path) - 1)
    for point, position in zip(spline.bezier_points, path, strict=True):
        point.co = position
        point.handle_left_type = point.handle_right_type = "AUTO"
    obj = bpy.data.objects.new(name, curve)
    bpy.context.scene.collection.objects.link(obj)
    curve.materials.append(material)


def add_dressing() -> None:
    before = set(bpy.context.scene.objects)
    group = bpy.data.collections.new("Everyday props")
    bpy.context.scene.collection.children.link(group)
    colors = {
        "linen": (0.32, 0.21, 0.133),
        "indigo": (0.047, 0.095, 0.139),
        "rust": (0.29, 0.075, 0.048),
        "ivory": (0.69, 0.62, 0.51),
        "walnut": (0.22, 0.127, 0.065),
        "paper": (0.43, 0.42, 0.34),
        "olive": (0.17, 0.25, 0.165),
    }
    m = {
        name: geometry.material(name, color, shader="diffuse")
        for name, color in colors.items()
    }

    tote_x = -0.57
    cube("Canvas tote", (tote_x, 4.18, 1.52), (0.35, 0.14, 0.33), m["linen"], 0.043)
    cube("Tote pocket", (tote_x, 4.106, 1.48), (0.23, 0.018, 0.17), m["walnut"], 0.016)
    cord(
        "Tote handles",
        (
            (-0.68, 4.13, 1.64),
            (-0.54, 4.15, 1.82),
            (-0.38, 4.16, 1.93),
            (-0.42, 4.15, 1.82),
            (-0.46, 4.13, 1.64),
        ),
        0.012,
        m["linen"],
    )
    cube("Wool scarf", (-0.33, 4.15, 1.67), (0.15, 0.047, 0.44), m["indigo"], 0.021)
    for index in range(7):
        x = -0.386 + index * 0.019
        cord(
            "Scarf fringe",
            ((x, 4.13, 1.468), (x - 0.005, 4.12, 1.429)),
            0.003,
            m["indigo"],
        )

    for index, color in enumerate(("rust", "olive", "ivory")):
        folded = cube(
            "Folded knitwear",
            (0.42, 4.02 - index * 0.019, 0.556 + index * 0.035),
            (0.30 - index * 0.032, 0.24, 0.042),
            m[color],
            0.018,
        )
        folded.rotation_euler.z = -0.06 + 0.063 * index
    for index, x in enumerate((-1.79, -1.99)):
        for z, size, color in (
            (0.028, (0.15, 0.28, 0.044), "ivory"),
            (0.070, (0.135, 0.24, 0.070), "rust"),
        ):
            slipper = cube(
                "Hall slipper", (x, 1.67 + 0.06 * index, z), size, m[color], 0.027
            )
            slipper.rotation_euler.z = 0.23 - 0.60 * index

    for x, z, width, height in ((-1.64, 1.53, 0.50, 0.47), (-1.03, 1.48, 0.37, 0.36)):
        cube(
            "Picture frame", (x, -0.120, z), (width, 0.044, height), m["walnut"], 0.012
        )
        cube(
            "Picture mat",
            (x, -0.145, z),
            (width - 0.061, 0.010, height - 0.06),
            m["ivory"],
            0.005,
        )
        for dx, dz, color in ((-0.054, 0.017, "olive"), (0.048, -0.027, "rust")):
            cube(
                "Print detail",
                (x + dx, -0.151, z + dz),
                (0.078, 0.002, 0.097),
                m[color],
                0.005,
            )
    for index, color in enumerate(("ivory", "paper", "indigo")):
        mail = cube(
            "Mail on console",
            (-1.86 + index * 0.055, -0.61, 0.785 + 0.007 * index),
            (0.20, 0.13, 0.008),
            m[color],
            0.004,
        )
        mail.rotation_euler.z = (index - 1) * pi / 13
    cylinder("Key dish", (-1.52, -0.53, 0.799), 0.10, 0.036, m["olive"])
    cylinder("Dish interior", (-1.52, -0.53, 0.817), 0.085, 0.004, m["paper"])
    key = cube(
        "Key on console",
        (-1.52, -0.54, 0.821),
        (0.068, 0.024, 0.004),
        m["walnut"],
        0.003,
    )
    key.rotation_euler.z = 0.39

    for obj in sorted(
        set(bpy.context.scene.objects) - before, key=lambda item: item.name
    ):
        for previous in tuple(obj.users_collection):
            previous.objects.unlink(obj)
        group.objects.link(obj)


def add_extra_clutter(materials: dict[str, bpy.types.Material]) -> None:
    """Place background objects outside the doorway, runner and umbrella layout."""
    for index, material in enumerate(("denim", "border", "oak")):
        cube(
            "Folded bag on shoe cabinet",
            (2.04, 2.66 - 0.024 * index, 2.08 + 0.032 * index),
            (0.41 - 0.05 * index, 0.32, 0.039),
            materials[material],
            0.013,
        )
    for x, y, z, size in (
        (-1.78, 0.66, 0.14, (0.48, 0.35, 0.28)),
        (-1.91, 1.05, 0.10, (0.31, 0.27, 0.20)),
        (1.84, -1.91, 0.18, (0.55, 0.39, 0.36)),
    ):
        cube("Household parcel", (x, y, z), size, materials["straw"], 0.016)
        cube(
            "Paper parcel label",
            (x + 0.05, y, z + size[2] / 2 + 0.003),
            (0.15, 0.10, 0.006),
            materials["trim"],
            0.002,
        )
    for z in (1.39, 1.96):
        cube(
            "Side-wall print frame",
            (2.395, 1.39, z),
            (0.045, 0.46, 0.38),
            materials["oak"],
            0.012,
        )
        cube(
            "Side-wall print",
            (2.370, 1.39, z),
            (0.006, 0.37, 0.29),
            materials["trim"],
        )
