"""Courtyard surfaces, fixtures and incidental exterior dressing."""

from math import cos, sin
from random import Random

import bpy

from spatial_benchmark.blender import geometry as g
from spatial_benchmark.blender.objects import cube, cylinder

Obj = bpy.types.Object
Material = bpy.types.Material
Point = tuple[float, float, float]
RGB = tuple[float, float, float]


def material(name: str, color: RGB, textured: bool, grain: float = 12) -> Material:
    result = g.material(name, color, shader="diffuse")
    if not textured:
        return result
    nodes = result.node_tree.nodes
    links = result.node_tree.links
    tex = nodes.new("ShaderNodeTexNoise")
    tex.inputs["Scale"].default_value = grain
    tex.inputs["Detail"].default_value = 2.0
    links.new(nodes.new("ShaderNodeTexCoord").outputs["Object"], tex.inputs["Vector"])
    tint = nodes.new("ShaderNodeValToRGB")
    for entry, gain in zip(tint.color_ramp.elements, (0.65, 1.13), strict=True):
        entry.color = (*[min(c * gain, 1) for c in color], 1)
    links.new(tex.outputs["Fac"], tint.inputs["Fac"])
    links.new(tint.outputs["Color"], nodes.get("Diffuse BSDF").inputs["Color"])
    return result


def box(
    name: str, xyz: Point, dimensions: Point, mat: Material, bevel: float = 0
) -> Obj:
    return cube(name, xyz, dimensions, mat, bevel)


def planar_shape(
    objects_name: str,
    point: Point,
    size: tuple[float, float],
    mat: Material,
    circle: bool,
) -> Obj:
    if circle:
        return cylinder(objects_name, point, size[0] / 2, 0.002, mat)
    return box(objects_name, point, (*size, 0.002), mat)


def sphere(name: str, point: Point, radius: float, mat: Material) -> Obj:
    bpy.ops.mesh.primitive_uv_sphere_add(
        segments=32, ring_count=16, radius=radius, location=point
    )
    obj = bpy.context.object
    obj.name = name
    obj.data.materials.append(mat)
    for face in obj.data.polygons:
        face.use_smooth = True
    return obj


def no_secondary(obj: Obj) -> None:
    obj.visible_shadow = False
    obj.visible_diffuse = False
    obj.visible_glossy = False
    obj.visible_transmission = False
    obj.visible_volume_scatter = False


def sunlight() -> None:
    bpy.ops.object.light_add(type="SUN", location=(0, 0, 4))
    lamp = bpy.context.object
    lamp.name = "Soft courtyard daylight"
    lamp.data.energy = 1.5
    lamp.data.angle = 0.11
    lamp.rotation_euler = (0.20, -0.38, -0.72)


def tile_mesh(mats: list[Material]) -> Obj:
    vertices, faces = [], []
    for i in range(-10, 10):
        for j in range(-9, 9):
            x0, x1 = i * 0.5 + 0.005, (i + 1) * 0.5 - 0.005
            y0, y1 = j * 0.5 + 0.005, (j + 1) * 0.5 - 0.005
            faces.append(tuple(range(len(vertices), len(vertices) + 4)))
            vertices.extend(((x0, y0, 0), (x1, y0, 0), (x1, y1, 0), (x0, y1, 0)))
    mesh = bpy.data.meshes.new("Paving stone faces")
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    for mat in mats:
        mesh.materials.append(mat)
    rng = Random(605)
    for face in mesh.polygons:
        face.material_index = rng.randrange(len(mats))
    tiles = bpy.data.objects.new("Continuous limestone paving", mesh)
    bpy.context.collection.objects.link(tiles)
    return tiles


def courtyard_floor(mats: dict[str, Material]) -> None:
    box("Mortar field below paving", (0, 0, -0.062), (10.1, 9.1, 0.12), mats["grout"])
    tile_mesh([mats[f"stone{n}"] for n in range(5)])
    for x, slot, name in (
        (-1.0, "dark", "Slate expansion strip"),
        (1.0, "brass", "Bronze expansion strip"),
    ):
        box(name, (x, 0, 0.002), (0.077, 8.96, 0.005), mats[slot])
        for j in range(-8, 9):
            cylinder(
                f"{name} fixing", (x, 0.25 + j * 0.5, 0.007), 0.011, 0.004, mats["zinc"]
            )
    box(
        "Long closed expansion seam",
        (0, -0.95, 0.005),
        (9.93, 0.082, 0.004),
        mats["seam"],
    )
    for y in (-0.989, -0.911):
        box("Closed joint lip", (0, y, 0.009), (9.95, 0.009, 0.005), mats["dark"])
    box("Open drainage run", (0, 0.95, 0.005), (9.93, 0.086, 0.004), mats["dark"])
    for j in range(-35, 36):
        box(
            "Drain grate rib",
            (j * 0.14, 0.95, 0.011),
            (0.014, 0.082, 0.007),
            mats["zinc"],
        )
    for y in (0.912, 0.988):
        box("Drain channel lip", (0, y, 0.009), (9.95, 0.010, 0.008), mats["zinc"])


def leaf_cluster(
    name: str, center: Point, mats: dict[str, Material], seed: int
) -> None:
    rng = Random(seed)
    vertices, faces = [], []
    for k in range(31):
        angle = k * 2.39996
        r = rng.uniform(0.095, 0.28)
        h = rng.uniform(0.06, 0.34)
        s = rng.uniform(0.035, 0.072)
        x, y, z = center
        a, b = cos(angle), sin(angle)
        faces.append(tuple(range(len(vertices), len(vertices) + 4)))
        vertices.extend(
            (
                (x, y, z),
                (x + 0.58 * r * a - s * b, y + 0.58 * r * b + s * a, z + h * 0.84),
                (x + r * a, y + r * b, z + h),
                (x + 0.58 * r * a + s * b, y + 0.58 * r * b - s * a, z + h * 0.80),
            )
        )
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    for key in ("leaf", "leaf_young", "leaf_dark"):
        mesh.materials.append(mats[key])
    for face in mesh.polygons:
        face.material_index = rng.randrange(3)
    plant = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(plant)


def planter(x: float, y: float, mats: dict[str, Material], seed: int) -> None:
    box("Sandstone trough", (x, y, 0.182), (0.60, 0.40, 0.36), mats["sandstone"], 0.021)
    box(
        "Trough hollow with soil",
        (x, y, 0.369),
        (0.53, 0.33, 0.012),
        mats["soil"],
        0.007,
    )
    for off in (-0.175, 0.04, 0.16):
        leaf_cluster(
            "Evergreen foliage", (x + off, y, 0.375), mats, seed + round(off * 100)
        )


def bench(x: float, y: float, mats: dict[str, Material]) -> None:
    for dx in (-0.49, 0.49):
        box(
            "Bench stone foot",
            (x + dx, y, 0.202),
            (0.15, 0.38, 0.402),
            mats["sandstone"],
            0.015,
        )
    for dy in (-0.169, -0.056, 0.056, 0.169):
        box(
            "Weathered chestnut bench slat",
            (x, y + dy, 0.435),
            (1.22, 0.107, 0.054),
            mats["wood"],
            0.007,
        )


def dress_court(mats: dict[str, Material]) -> None:
    for i, (x, y) in enumerate(
        ((-3.70, -0.54), (-1.47, 1.37), (2.42, -3.94), (3.58, 3.72))
    ):
        planter(x, y, mats, 11 + i)
    for x, y in ((-3.7, 1.43), (3.5, -2.55), (1.17, 4.05)):
        bench(x, y, mats)
    box(
        "Sunlit limestone garden wall",
        (4.08, 0, 0.62),
        (0.21, 8.98, 1.24),
        mats["sandstone"],
        0.02,
    )
    box(
        "Wall continuous coping",
        (4.08, 0, 1.25),
        (0.28, 9.05, 0.09),
        mats["stone1"],
        0.012,
    )
    for j in (-3.24, -1.0, 1.0, 3.24):
        box(
            "Stone pillar pilaster",
            (3.98, j, 0.69),
            (0.32, 0.245, 1.38),
            mats["sandstone"],
            0.022,
        )


def materials(textured: bool) -> dict[str, Material]:
    colors = {
        "stone0": (0.37, 0.32, 0.25),
        "stone1": (0.43, 0.37, 0.30),
        "stone2": (0.46, 0.42, 0.35),
        "stone3": (0.37, 0.34, 0.28),
        "stone4": (0.40, 0.37, 0.31),
        "sandstone": (0.56, 0.49, 0.38),
        "grout": (0.205, 0.178, 0.144),
        "dark": (0.049, 0.059, 0.062),
        "seam": (0.265, 0.13, 0.072),
        "zinc": (0.43, 0.45, 0.40),
        "brass": (0.57, 0.312, 0.12),
        "wood": (0.246, 0.131, 0.071),
        "soil": (0.094, 0.061, 0.043),
        "leaf": (0.077, 0.192, 0.082),
        "leaf_dark": (0.053, 0.106, 0.045),
        "leaf_young": (0.151, 0.24, 0.088),
        "pad_trace": (0.235, 0.189, 0.145),
        "dust": (0.366, 0.329, 0.269),
        "socket": (0.012, 0.015, 0.016),
        "yellow": (0.67, 0.413, 0.075),
        "cabinet": (0.273, 0.158, 0.081),
        "rubber": (0.052, 0.046, 0.036),
        "amber": (0.88, 0.46, 0.047),
        "blue": (0.055, 0.255, 0.73),
        "red": (0.72, 0.073, 0.056),
        "green": (0.073, 0.44, 0.119),
    }
    grain_surfaces = {"wood", "cabinet", "sandstone", "soil"} | {
        f"stone{n}" for n in range(5)
    }
    return {
        name: material(
            name,
            rgb,
            textured and name in grain_surfaces,
            32 if name.startswith("stone") else 19,
        )
        for name, rgb in colors.items()
    }
