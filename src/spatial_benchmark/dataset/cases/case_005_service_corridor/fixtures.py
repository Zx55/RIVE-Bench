"""Blender components for office fixtures, loose props, and carts."""

from math import cos, pi, sin, tau

import bpy

from spatial_benchmark.blender.objects import cube, cylinder
from spatial_benchmark.dataset.authoring.spec import Record

Material = bpy.types.Material
Object = bpy.types.Object


def furnishings(box: Record, palette: dict[str, Material], detail: bool) -> None:
    name, kind = box["id"], box["kind"]
    x, y, z = box["center"]
    w, d, h = box["size"]
    bevel = 0.017 if detail else 0
    colors = {
        "lift": "metal",
        "copier": "ivory",
        "fridge": "ivory",
        "board": "wood",
        "papers": "ivory",
        "bin": "locker",
        "parcels": "parcels",
        "coffee": "rubber",
        "cups": "ivory",
        "plant": "green",
    }

    signs = {
        "copy-sign": ("COPY ROOM", "blue-wall"),
        "kitchen-sign": ("KITCHENETTE", "warm-wall"),
        "lift-sign": ("FREIGHT LIFT", "metal"),
    }
    if kind in signs:
        caption, color = signs[kind]
        cube(name, (x, y, z), (w, d, h), palette[color], 0.007 if detail else 0)
        curve = bpy.data.curves.new(f"{name}-lettering", "FONT")
        curve.body = caption
        curve.align_x, curve.align_y = "CENTER", "CENTER"
        curve.size = w * 0.15
        curve.materials.append(palette["ivory"])
        text = bpy.data.objects.new(f"{name}-lettering", curve)
        bpy.context.scene.collection.objects.link(text)
        text.location = (x, y - d / 2 - 0.002, z)
        text.rotation_euler.x = pi / 2
        return

    if kind == "plant" and detail:
        cylinder(name, (x, y, 0.20), min(w, d) * 0.39, 0.38, palette["parcels"])
        for index in range(9):
            theta = tau * index / 9
            bpy.ops.mesh.primitive_uv_sphere_add(
                segments=12,
                ring_count=6,
                location=(
                    x + 0.13 * cos(theta),
                    y + 0.13 * sin(theta),
                    0.61 + 0.03 * (index % 3),
                ),
            )
            leaf = bpy.context.object
            leaf.name = f"{name}-leaf-{index}"
            leaf.scale = (0.07, 0.10, 0.33)
            leaf.rotation_euler = (0.26 * cos(theta), 0.26 * sin(theta), theta)
            leaf.data.materials.append(palette["green"])
        return

    if kind == "board":
        bulletin(box, palette, bevel)
        return
    if kind == "copier":
        photocopier(box, palette, bevel)
        return
    if kind == "cups":
        for index, offset in enumerate((-0.13, 0.0, 0.13)):
            y0 = y + offset
            cylinder(
                f"{name}-mug-{index}", (x, y0, z), 0.046, h * 0.62, palette["ivory"]
            )
            cube(
                f"{name}-opening-{index}",
                (x, y0, z + h * 0.31),
                (0.047, 0.045, 0.005),
                palette["metal"],
                0.002,
            )
        return

    cube(name, (x, y, z), (w, d, h), palette[colors.get(kind, kind)], bevel)
    if kind == "counter":
        cube(
            f"{name}-worktop",
            (x, y, z + h / 2 - 0.03),
            (w, d, 0.06),
            palette["wood"],
            bevel,
        )
        cube(
            f"{name}-sink",
            (x, y + 0.45, z + h / 2),
            (w * 0.72, 0.49, 0.025),
            palette["metal"],
            bevel,
        )
        cylinder(
            f"{name}-faucet",
            (x + 0.19, y + 0.48, z + h / 2 + 0.07),
            0.018,
            0.16,
            palette["metal"],
        )
    elif kind == "fridge":
        for height in (-0.40, 0.38):
            cube(
                f"{name}-pull-{height}",
                (x - 0.16, y - d / 2, z + height),
                (0.048, 0.060, 0.18),
                palette["metal"],
                bevel,
            )
    elif kind == "shelf":
        face = y - d / 2 if y > -7 else y + d / 2
        for index in range(4):
            cube(
                f"{name}-rail-{index}",
                (x, face, z + (index - 1.5) * 0.42),
                (w, 0.028, 0.038),
                palette["metal"],
                bevel,
            )
        for index, offset in enumerate((-0.37, -0.12, 0.12, 0.37)):
            if w > 1:
                cube(
                    f"{name}-upright-{index}",
                    (x + w * offset, face, z),
                    (0.065, 0.035, h),
                    palette["metal"],
                    bevel,
                )
    elif kind == "lift":
        cube(
            "lift-center-seam",
            (x, y - d / 2, z),
            (0.018, 0.014, h),
            palette["rubber"],
            0,
        )
        for flank in (-1, 1):
            cube(
                f"lift-jamb-{flank}",
                (x + flank * (w / 2 + 0.05), y, z),
                (0.10, 0.11, h),
                palette["metal"],
                bevel,
            )
        cube(
            "lift-transom",
            (x, y - 0.015, 2.28),
            (w + 0.19, 0.13, 0.15),
            palette["metal"],
            bevel,
        )
        cube(
            "lift-call-button",
            (x + w / 2 + 0.20, y, 1.06),
            (0.12, 0.10, 0.26),
            palette["rubber"],
            bevel,
        )
    elif kind in {"parcels", "bin", "papers", "coffee"} and detail:
        accent = palette["ivory"] if kind in {"parcels", "coffee"} else palette["metal"]
        for index in range(3):
            cube(
                f"{name}-detail-{index}",
                (x, y - d / 2, z + (index - 1) * h * 0.22),
                (w * (0.36 + 0.14 * (index % 2)), 0.008, min(h * 0.16, 0.045)),
                accent,
                0.003,
            )


def bulletin(box: Record, palette: dict[str, Material], bevel: float) -> None:
    name = box["id"]
    x, y, z = box["center"]
    w, d, h = box["size"]
    cube(name, (x, y, z), (w, d, h), palette["wood"], bevel)
    for index, offset in enumerate((-0.22, 0.03, 0.25)):
        zz = z + (0.017 if index == 1 else -0.027)
        color = ("ivory", "grout", "ivory")[index]
        if w < d:
            at, size = (x + w / 2, y + offset * d, zz), (0.008, d * 0.19, h * 0.73)
        else:
            at, size = (x + offset * w, y - d / 2, zz), (w * 0.19, 0.008, h * 0.73)
        cube(f"{name}-sheet-{index}", at, size, palette[color], 0.002)


def photocopier(box: Record, palette: dict[str, Material], bevel: float) -> None:
    name = box["id"]
    x, y, z = box["center"]
    w, d, h = box["size"]
    bottom = z - h / 2
    cube(name, (x, y, z - 0.115), (w, d, h - 0.23), palette["ivory"], bevel)
    cube(
        f"{name}-lid",
        (x, y, bottom + h - 0.049),
        (w * 0.97, d * 0.97, 0.098),
        palette["ivory"],
        bevel,
    )
    cube(
        f"{name}-scanner",
        (x - 0.025, y + 0.035, bottom + h - 0.009),
        (w * 0.72, d * 0.62, 0.018),
        palette["metal"],
        bevel,
    )
    cube(
        f"{name}-display",
        (x + w * 0.32, y - 0.125, bottom + h - 0.024),
        (0.106, 0.157, 0.042),
        palette["rubber"],
        bevel,
    )
    cube(
        f"{name}-dark-slot",
        (x, y, bottom + h - 0.162),
        (w * 0.96, d * 0.88, 0.125),
        palette["metal"],
        bevel,
    )
    for index in range(3):
        cube(
            f"{name}-paper-stack-{index}",
            (x + w * 0.22, y - 0.075, bottom + h - 0.206 + 0.005 * index),
            (w * 0.54, d * 0.39, 0.006),
            palette["ivory"],
            0,
        )


def carts(
    layout: Record, palette: dict[str, Material], detail: bool
) -> tuple[dict[str, Object], dict[str, list[Object]]]:
    badges = {}
    handles = {}
    depth = layout["cart_length"]
    y = layout["stock_y"]
    bevel = 0.012 if detail else 0.004
    for cart in layout["carts"]:
        name, x, w = cart["id"], cart["x"], cart["width"]
        for level, z, thickness in (("base", 0.211, 0.064), ("tray", 0.66, 0.064)):
            cube(
                f"{name}-{level}",
                (x, y, z),
                (w, depth, thickness),
                palette["cart"],
                bevel,
            )
        for flank in (-1, 1):
            for end in (-1, 1):
                xx = x + flank * (w / 2 - 0.028)
                yy = y + end * (depth / 2 - 0.094)
                cube(
                    f"{name}-upright-{flank}-{end}",
                    (xx, yy, 0.44),
                    (0.045, 0.044, 0.41),
                    palette["metal"],
                    bevel,
                )
                # Recess the front casters to leave the axle plate visible from the aisle.
                wheel_y = yy - 0.075 if end > 0 else yy
                wheel = cylinder(
                    f"{name}-wheel-{flank}-{end}",
                    (xx, wheel_y, 0.087),
                    0.087,
                    0.056,
                    palette["rubber"],
                )
                wheel.rotation_euler.y = pi / 2

        # The raised badge is readable when the cart sides are below the frame.
        front = y + depth / 2 - 0.02
        cube(
            f"{name}-front-apron",
            (x, front, 0.438),
            (w - 0.018, 0.036, 0.435),
            palette["cart"],
            bevel,
        )
        cube(
            f"{name}-badge-post",
            (x, front, 0.82),
            (0.032, 0.035, 0.29),
            palette["metal"],
            bevel,
        )
        cube(
            f"{name}-badge-mount",
            (x, front, 0.99),
            (0.12, 0.038, 0.105),
            palette["metal"],
            bevel,
        )
        badges[name] = cube(
            f"{name}-badge",
            (x, front + 0.021, 0.99),
            (0.105, 0.003, 0.095),
            palette["neutral"],
            0,
        )
        badges[name].visible_diffuse = False
        badges[name].visible_glossy = False
        # Only the front face is painted. Its side and rear edges are the mount colour.
        badges[name].data.materials.append(palette["metal"])
        for face in badges[name].data.polygons:
            if face.normal.y < 0.99:
                face.material_index = 1
        rear = y - depth / 2 + 0.040
        cart_handles = []
        if cart["loop"]:
            for flank in (-1, 1):
                cart_handles.append(
                    cube(
                        f"{name}-loop-leg-{flank}",
                        (x + flank * 0.14, rear, 0.888),
                        (0.037, 0.049, 0.43),
                        palette["metal"],
                        bevel,
                    )
                )
            cart_handles.append(
                cube(
                    f"{name}-loop-top",
                    (x, rear, 1.102),
                    (0.31, 0.048, 0.049),
                    palette["metal"],
                    bevel,
                )
            )
        else:
            cart_handles.append(
                cube(
                    f"{name}-bar-stem",
                    (x, rear, 0.887),
                    (0.044, 0.048, 0.43),
                    palette["metal"],
                    bevel,
                )
            )
            cart_handles.append(
                cube(
                    f"{name}-bar-top",
                    (x, rear, 1.102),
                    (0.24, 0.048, 0.049),
                    palette["metal"],
                    bevel,
                )
            )
        handles[name] = cart_handles
    return badges, handles
