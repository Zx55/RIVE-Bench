"""Build the cabinet, covered lanes, receiver tubs and optional bakery props."""

from math import atan2, hypot

import bpy

from spatial_benchmark.blender.objects import cube, cylinder
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.cases.case_035_bakery_transfer.layout import (
    ENTRY_X,
    FRAME_BOLTS,
    GATE_RADIUS,
    GATE_Z,
    GUIDE_HALF_WIDTH,
    HIGH_HOOD_Y,
    LOW_HOOD_Y,
    RECEIVER_SUPPORTS,
    TUB_RIM_Z,
)

Obj = bpy.types.Object
Material = bpy.types.Material
PALETTE = {
    "steel": (0.27, 0.31, 0.32),
    "roller": (0.46, 0.50, 0.53),
    "plate": (0.30, 0.34, 0.36),
    "side": (0.18, 0.21, 0.22),
    "hood": (0.40, 0.45, 0.46),
    "shutter": (0.055, 0.066, 0.075),
    "green": (0.045, 0.30, 0.093),
    "yellow": (0.95, 0.62, 0.018),
    "brass": (0.58, 0.33, 0.11),
    "floor": (0.42, 0.39, 0.34),
    "grout": (0.31, 0.29, 0.26),
    "A": (0.018, 0.10, 0.44),
    "B": (0.028, 0.30, 0.060),
    "C": (0.78, 0.29, 0.015),
    "D": (0.54, 0.035, 0.025),
    "dough": (0.64, 0.29, 0.09),
    "flour": (0.76, 0.66, 0.52),
    "linen": (0.38, 0.13, 0.12),
    "wood": (0.35, 0.20, 0.10),
}
METAL = {"steel", "roller", "plate", "side", "hood", "brass"}
ESSENTIAL = {"A", "B", "C", "D", "shutter", "green", "yellow", "brass"}


def palette(graybox: bool) -> dict[str, Material]:
    result = {}
    for name, color in PALETTE.items():
        if graybox and name not in ESSENTIAL:
            color = (sum(color) / 3,) * 3
        material = bpy.data.materials.new(name)
        material.diffuse_color = (*color, 1)
        material.use_nodes = True
        surface = material.node_tree.nodes.get("Principled BSDF")
        surface.inputs["Base Color"].default_value = (*color, 1)
        surface.inputs["Roughness"].default_value = 0.42 if name in METAL else 0.59
        surface.inputs["Metallic"].default_value = (
            0.28 if name in METAL and not graybox else 0.0
        )
        result[name] = material
    return result


def meters(p: tuple[int | float, ...]) -> tuple[float, ...]:
    return tuple(v / 1000 for v in p)


def solid(
    name: str,
    lo: tuple[int | float, int | float, int | float],
    hi: tuple[int | float, int | float, int | float],
    material: Material,
    bevel: float = 0.005,
) -> Obj:
    mid = tuple((a + b) / 2 for a, b in zip(lo, hi, strict=True))
    size = tuple(b - a for a, b in zip(lo, hi, strict=True))
    return cube(name, meters(mid), meters(size), material, bevel=bevel)


def round_part(
    name: str,
    x: int | float,
    y: int | float,
    z: int | float,
    radius: int | float,
    height: int | float,
    material: Material,
) -> Obj:
    return cylinder(name, meters((x, y, z)), radius / 1000, height / 1000, material)


def lane_bar(
    name: str,
    start: tuple[int, int],
    end: tuple[int, int],
    material: Material,
) -> Obj:
    x0, y0 = start
    x1, y1 = end
    bar = cube(
        name,
        meters(((x0 + x1) / 2, (y0 + y1) / 2, 1145)),
        meters((hypot(x1 - x0, y1 - y0) + 12, 24, 105)),
        material,
    )
    bar.rotation_euler.z = atan2(y1 - y0, x1 - x0)
    return bar


def loader(world: Record, p: dict[str, Material]) -> None:
    solid(
        "Continuous roller deck", (290, 60, 985), (3310, HIGH_HOOD_Y, 1060), p["side"]
    )
    solid("Green fixed side rail", (170, 60, 990), (290, 4690, 1105), p["green"])
    solid("Plain fixed side rail", (3310, 60, 990), (3460, 4690, 1105), p["steel"])
    solid("Front bumper", (170, 30, 960), (3460, 110, 1135), p["steel"])
    for i, (entry, gate) in enumerate(zip(ENTRY_X, world["discharge"], strict=True), 1):
        gx, _ = gate
        for offset in (-GUIDE_HALF_WIDTH, GUIDE_HALF_WIDTH):
            lane_bar(
                f"Continuous divider of guide {i}",
                (entry + offset, 110),
                (gx + offset, HIGH_HOOD_Y),
                p["steel"],
            )
        for y in range(150, HIGH_HOOD_Y, 66):
            x = entry + (gx - entry) * (y - 110) / (HIGH_HOOD_Y - 110)
            roller = round_part(
                f"Same-deck roller {i}", x, y, 1083, 25, 220, p["roller"]
            )
            roller.rotation_euler.y = 1.5707963267948966

    selected = ENTRY_X[world["marked_intake"]]
    solid(
        "Yellow marked loading sled",
        (selected - 96, 210, 1110),
        (selected + 96, 482, 1185),
        p["yellow"],
        bevel=0.014,
    )
    solid(
        "Inset metal lip on yellow sled",
        (selected - 57, 225, 1185),
        (selected + 57, 250, 1199),
        p["shutter"],
    )
    solid(
        "Opaque maintenance hood",
        (290, LOW_HOOD_Y, 1234),
        (3310, HIGH_HOOD_Y, 1295),
        p["hood"],
        bevel=0.027,
    )
    for x in (290, 3282):
        solid(
            "Hood skirt", (x, LOW_HOOD_Y, 1070), (x + 28, HIGH_HOOD_Y, 1248), p["hood"]
        )
    for y in (LOW_HOOD_Y + 45, HIGH_HOOD_Y - 40):
        for x in (500, 1810, 3110):
            solid(
                "Cover lifting handle",
                (x - 71, y - 16, 1290),
                (x + 71, y + 16, 1347),
                p["shutter"],
            )
    for x in (700, 1820, 2920):
        for y in range(1100, 1420, 47):
            solid(
                "Hood ventilation indentation",
                (x - 76, y, 1294),
                (x + 76, y + 7, 1297),
                p["side"],
                0,
            )


def receiver_shell(p: dict[str, Material]) -> None:
    for i, (lo, hi) in enumerate(RECEIVER_SUPPORTS, 1):
        solid(f"Receiver frame support {i}", lo, hi, p["side"], 0)
    solid("Receiver closure underside", (175, 3420, 346), (3455, 4690, 377), p["side"])
    for i, (x, y) in enumerate(FRAME_BOLTS, 1):
        round_part(f"Corner bolt {i}", x, y, 1109, 25, 15, p["brass"])
        solid(
            f"Recessed bolt slot {i}",
            (x - 10, y - 3, 1116),
            (x + 10, y + 3, 1117),
            p["shutter"],
            0,
        )


def bore(plate: Obj, x: int, y: int, material: Material) -> None:
    tool = round_part("Temporary bore tool", x, y, GATE_Z, GATE_RADIUS, 200, material)
    bpy.context.view_layer.objects.active = plate
    modifier = plate.modifiers.new("Round gate cutout", "BOOLEAN")
    modifier.operation = "DIFFERENCE"
    modifier.object = tool
    bpy.ops.object.modifier_apply(modifier=modifier.name)
    bpy.data.objects.remove(tool, do_unlink=True)


def terminal(world: Record, p: dict[str, Material]) -> tuple[list[Obj], list[Obj]]:
    plate = solid(
        "Opaque gate plate", (289, 3428, 1030), (3311, 4660, GATE_Z), p["plate"], 0
    )
    bpy.context.view_layer.update()
    bpy.context.view_layer.objects.active = plate
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    fittings = [plate]
    shutters = []
    for i, (x, y) in enumerate(world["discharge"], 1):
        bore(plate, x, y, p["plate"])
        shutters.append(
            round_part(
                f"Opaque gate shutter {i}",
                x,
                y,
                GATE_Z + 14,
                GATE_RADIUS + 15,
                28,
                p["shutter"],
            )
        )
        fittings.append(
            round_part(
                f"Shutter hub {i}", x + 76, y + 26, GATE_Z + 33, 19, 10, p["roller"]
            )
        )
        for offset in (-GUIDE_HALF_WIDTH, GUIDE_HALF_WIDTH):
            fittings.append(
                lane_bar(
                    f"Terminal divider of guide {i}",
                    (x + offset, HIGH_HOOD_Y),
                    (x + offset, y - GATE_RADIUS - 13),
                    p["steel"],
                )
            )
        for ry in range(HIGH_HOOD_Y + 45, y - GATE_RADIUS - 28, 62):
            roller = round_part(
                f"Terminal roller {i}", x, ry, 1083, 25, 220, p["roller"]
            )
            roller.rotation_euler.y = 1.5707963267948966
            fittings.append(roller)
    return fittings, shutters


def tubs(world: Record, p: dict[str, Material]) -> None:
    for tub in world["mouths"]:
        a, b, c, d = (tub[key] for key in ("left", "right", "near", "far"))
        name = tub["label"]
        for label, lo, hi in (
            ("left", (a - 22, c - 22), (a, d + 22)),
            ("right", (b, c - 22), (b + 22, d + 22)),
            ("near", (a, c - 22), (b, c)),
            ("far", (a, d), (b, d + 22)),
        ):
            solid(
                f"Tub {name} {label} rim", (*lo, 429), (*hi, TUB_RIM_Z), p[name], 0.002
            )
        solid(
            f"Tub {name} bottom",
            (a - 15, c - 15, 409),
            (b + 15, d + 15, 434),
            p[name],
            0.006,
        )


def shop(p: dict[str, Material], graybox: bool) -> None:
    solid("Tile grout", (-2200, -2000, -55), (5800, 6500, -35), p["grout"])
    for x in range(-2100, 5800, 500):
        for y in range(-1950, 6450, 500):
            color = "floor" if graybox or ((x + y) // 500) % 3 else "grout"
            solid(
                "Baking room porcelain tile",
                (x, y, -35),
                (x + 494, y + 494, 0),
                p[color],
                0.003,
            )
    for x in (210, 3400):
        for y in (190, 1280, 2440, 3550, 4540):
            solid(
                "Cabinet square leg",
                (x - 36, y - 39, 0),
                (x + 36, y + 39, 1000),
                p["steel"],
            )
    for x in (245, 3353):
        solid("Floor kick panel", (x - 15, 140, 180), (x + 15, 3480, 900), p["side"])


def clutter(p: dict[str, Material]) -> None:
    for x, y in ((720, -455), (2170, -495), (2980, 5100)):
        solid(
            "Bread holding tray",
            (x - 260, y - 158, 155),
            (x + 260, y + 158, 180),
            p["steel"],
        )
        for i in range(4):
            for j in range(2):
                xx, yy = x - 187 + 125 * i, y - 72 + 145 * j
                bpy.ops.mesh.primitive_uv_sphere_add(
                    segments=20, ring_count=12, location=meters((xx, yy, 204))
                )
                bun = bpy.context.object
                bun.name = "Proofing bread roll"
                bun.scale = meters((50, 47, 33))
                bun.data.materials.append(p["dough"])
                for polygon in bun.data.polygons:
                    polygon.use_smooth = True
                solid(
                    "Bread score",
                    (xx - 18, yy - 3, 234),
                    (xx + 22, yy + 4, 237),
                    p["wood"],
                    0.002,
                )
    for x, y in ((3610, 748), (3710, 1930), (3590, 3770), (-105, 4655)):
        solid(
            "Bakery ingredient crate",
            (x - 118, y - 157, 0),
            (x + 118, y + 157, 282),
            p["wood"],
        )
        solid(
            "Folded bakery cloth",
            (x - 94, y - 94, 276),
            (x + 68, y + 135, 316),
            p["linen"],
        )
    for x, y in ((-190, 430), (-190, 3740), (3630, 4442)):
        bowl = round_part(
            "Stainless nested mixing bowl", x, y, 119, 113, 192, p["roller"]
        )
        inset = round_part("Temporary bowl hollow", x, y, 159, 99, 150, p["roller"])
        bpy.context.view_layer.objects.active = bowl
        opening = bowl.modifiers.new("Hollow steel interior", "BOOLEAN")
        opening.operation = "DIFFERENCE"
        opening.object = inset
        bpy.ops.object.modifier_apply(modifier=opening.name)
        bpy.data.objects.remove(inset, do_unlink=True)
        round_part("Flour or dough matte center", x, y, 94, 87, 11, p["flour"])
