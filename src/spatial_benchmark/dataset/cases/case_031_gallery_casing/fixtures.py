"""Build tile-grid, display enclosure, and gallery objects in tile units."""

import bpy

from spatial_benchmark.blender import geometry as g
from spatial_benchmark.blender.objects import cube, cylinder
from spatial_benchmark.dataset.cases.case_031_gallery_casing.layout import TILE_M, World

Material = bpy.types.Material
Obj = bpy.types.Object


def xyz(p: tuple[float, float, float]) -> tuple[float, float, float]:
    a, b, c = p
    return a * TILE_M, b * TILE_M, c * TILE_M


def box(
    name: str,
    lo: tuple[float, float, float],
    hi: tuple[float, float, float],
    mat: Material,
    bevel: float = 0,
) -> Obj:
    midpoint = tuple((a + b) / 2 for a, b in zip(lo, hi, strict=True))
    span = tuple(b - a for a, b in zip(lo, hi, strict=True))
    return cube(name, xyz(midpoint), xyz(span), mat, bevel * TILE_M)


def palette(graybox: bool) -> dict[str, Material]:
    colors = {
        "floor_0": (0.45, 0.421, 0.365),
        "floor_1": (0.48, 0.451, 0.396),
        "floor_2": (0.51, 0.482, 0.430),
        "grout": (0.19, 0.182, 0.161),
        "wood": (0.43, 0.282, 0.151),
        "trim": (0.28, 0.193, 0.122),
        "panel": (0.60, 0.511, 0.387),
        "green": (0.022, 0.265, 0.149),
        "blue": (0.027, 0.125, 0.415),
        "core": (0.248, 0.259, 0.267),
        "ink": (0.026, 0.027, 0.03),
        "brass": (0.68, 0.34, 0.058),
        "framing": (0.069, 0.068, 0.057),
        "white": (0.68, 0.673, 0.603),
        "gallery": (0.64, 0.622, 0.565),
        "coral": (0.54, 0.173, 0.089),
        "teal": (0.07, 0.33, 0.31),
        "canvas": (0.72, 0.68, 0.54),
        "cloth": (0.26, 0.314, 0.273),
    }
    return {
        key: g.material(key, rgb, shader="emission" if graybox else "diffuse")
        for key, rgb in colors.items()
    }


def tile_floor(mat: dict[str, Material]) -> None:
    box("Structural floor", (-10.4, -9.2, -0.3), (48.2, 13.2, -0.030), mat["grout"])
    vertices = []
    faces = []
    colors = []
    for x in range(-10, 48):
        for y in range(-9, 13):
            base = len(vertices)
            vertices.extend(
                xyz((x + a, y + b, 0))
                for a, b in (
                    (0.022, 0.022),
                    (0.978, 0.022),
                    (0.978, 0.978),
                    (0.022, 0.978),
                )
            )
            faces.append(tuple(base + k for k in range(4)))
            colors.append((x % 2 + 2 * (y % 2)) % 3)

    mesh = bpy.data.meshes.new("Tiled gallery plane")
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    obj = bpy.data.objects.new("Continuous square tiles", mesh)
    bpy.context.collection.objects.link(obj)
    for key in ("floor_0", "floor_1", "floor_2"):
        obj.data.materials.append(mat[key])
    for face, index in zip(mesh.polygons, colors, strict=True):
        face.material_index = index


def art(
    label: str,
    x: float,
    z: float,
    mat: dict[str, Material],
    theme: str,
) -> None:
    y = 8.25
    box(
        f"{label} wood frame",
        (x - 1.2, y - 0.065, z - 1.1),
        (x + 1.2, y + 0.05, z + 1.1),
        mat["framing"],
        0.02,
    )
    box(
        f"{label} canvas",
        (x - 1.13, y - 0.080, z - 1.03),
        (x + 1.13, y - 0.059, z + 1.03),
        mat["canvas"],
    )
    for i, (lo, hi) in enumerate(((-0.83, -0.17), (-0.34, 0.54), (0.51, 0.89)), 1):
        color = theme if i != 2 else "white"
        box(
            f"{label} print {i}",
            (x + lo, y - 0.092, z - 0.70 + i * 0.30),
            (x + hi, y - 0.078, z + 0.13 + i * 0.17),
            mat[color],
        )
    box(
        f"{label} wall label",
        (x + 1.4, y - 0.024, z - 0.30),
        (x + 1.78, y + 0.028, z - 0.04),
        mat["white"],
        0.012,
    )


def room(mat: dict[str, Material], realistic: bool, extra: bool) -> None:
    tile_floor(mat)
    if not realistic:
        return
    box(
        "Main exhibit gallery wall",
        (-10.4, 8.30, -0.012),
        (48.2, 8.48, 9.0),
        mat["gallery"],
    )
    box("Gallery skirting", (-10.4, 8.21, 0), (48.2, 8.31, 0.23), mat["white"], 0.018)
    box(
        "Ceiling suspension rail",
        (-10.4, 8.23, 4.15),
        (48.2, 8.37, 4.27),
        mat["trim"],
        0.015,
    )
    for n, x in enumerate(range(-9, 46, 6), 1):
        art(f"Collection folio {n} stem", x + 0.1, 3.2, mat, "teal")
        art(f"Collection folio {n} cross", x + 2.85, 3.2, mat, "coral")

    if not extra:
        return

    for x in range(-9, 46, 6):
        for a in (x - 0.75, x + 0.75):
            box(
                "Bench foot",
                (a - 0.07, 6.6, 0.02),
                (a + 0.07, 7.57, 1.08),
                mat["framing"],
                0.022,
            )
        box(
            "Gallery seat cushion",
            (x - 1.04, 6.53, 1.05),
            (x + 1.04, 7.64, 1.29),
            mat["cloth"],
            0.12,
        )
    for n in range(-9, 46, 6):
        x = n + 2.145
        box(
            "Gallery instrument plinth",
            (x - 0.42, 7.0, 0),
            (x + 0.42, 7.84, 2.0),
            mat["white"],
            0.06,
        )
        sphere(x, 7.43, 2.33, mat["coral"])

    box(
        "Artifact transport crate",
        (-0.97, -5.1, 0.0),
        (0.29, -3.9, 0.67),
        mat["panel"],
        0.05,
    )
    box("Crate lid", (-0.99, -5.12, 0.62), (0.32, -3.87, 0.75), mat["wood"], 0.055)


def sphere(x: float, y: float, z: float, material: Material) -> None:
    bpy.ops.mesh.primitive_uv_sphere_add(
        segments=32,
        ring_count=16,
        radius=0.36 * TILE_M,
        location=xyz((x, y, z)),
    )
    obj = bpy.context.object
    obj.name = "Ceramic vessel display"
    obj.data.materials.append(material)
    bpy.ops.object.shade_smooth()


def end_marks(total: float, mat: dict[str, Material]) -> None:
    for x, name in ((0.0, "green"), (total, "blue")):
        if name == "green":
            lo, hi, a, b = x, x + 0.13, x - 0.27, x
        else:
            lo, hi, a, b = x - 0.13, x, x, x + 0.27
        box(
            f"{name.capitalize()} end stop", (lo, 0, 0), (hi, 4, 0.87), mat[name], 0.013
        )
        box(
            f"{name.capitalize()} floor datum",
            (a, -0.49, 0.002),
            (b, 0, 0.010),
            mat[name],
        )
    box(
        "Brass centerline inlay", (-0.82, 1.961, 0.002), (0, 2.039, 0.010), mat["brass"]
    )


def casing(world: World, role: int, mat: dict[str, Material]) -> None:
    left, right, total = (v / 1000 for v in (world.left, world.inner_blue, world.total))
    box("Hidden masonry core", (left, 0.118, 0), (right, 3.882, 0.839), mat["core"])
    for y0, y1 in ((0.0, 0.118), (3.882, 4.0)):
        box(
            "Long casing apron",
            (0.13, y0, 0),
            (total - 0.13, y1, 0.83),
            mat["wood"],
            0.014,
        )
        box(
            "Long siding foot rail",
            (0.13, y0, 0.02),
            (total - 0.13, y1, 0.12),
            mat["trim"],
            0.013,
        )

    end_marks(total, mat)
    start = left if role == 2 else 0.13
    end = right if role == 3 else total - 0.13
    box(
        "Removable service lids",
        (start, 0.04, 0.84),
        (end, 3.96, 0.92),
        mat["panel"],
        0.016,
    )
    for y in (0.22, 1.37, 2.62, 3.78):
        box(
            "Long flush lid join",
            (start + 0.016, y, 0.918),
            (end - 0.016, y + 0.025, 0.927),
            mat["trim"],
        )

    if role in (2, 3):
        x = left if role == 2 else right
        a, b = (x - 0.045, x) if role == 2 else (x, x + 0.045)
        box("Dark masonry toe trim", (a, 0.26, 0.002), (b, 3.74, 0.016), mat["ink"])


def sockets(world: World, mat: dict[str, Material]) -> None:
    for label, (i, j) in zip("ABCD", world.sockets, strict=True):
        x, y = i / 1000, j / 1000
        for part, radius, mid, depth, name in (
            ("ring", 0.156, 0.014, 0.022, "framing"),
            ("disk", 0.112, 0.031, 0.024, "brass"),
            ("center", 0.035, 0.048, 0.012, "ink"),
        ):
            cylinder(
                f"Socket {label} {part}",
                xyz((x, y, mid)),
                radius * TILE_M,
                depth * TILE_M,
                mat[name],
            )
        font = bpy.data.curves.new(f"Socket {label} label", "FONT")
        font.body = label
        font.align_x = "CENTER"
        font.align_y = "CENTER"
        font.size = 0.32 * TILE_M
        obj = bpy.data.objects.new(f"Socket {label} label", font)
        obj.location = xyz((x + 0.24, y - 0.226, 0.018))
        obj.data.materials.append(mat["ink"])
        bpy.context.collection.objects.link(obj)
