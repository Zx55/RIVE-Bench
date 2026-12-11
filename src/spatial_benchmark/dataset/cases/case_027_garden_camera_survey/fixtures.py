"""Planting-bed, trellis, survey datums, and garden dressing meshes."""

from math import pi

import bpy

from spatial_benchmark.blender import geometry as g
from spatial_benchmark.blender.objects import cylinder
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.cases.case_027_garden_camera_survey.layout import (
    RIM_Z,
    TRELLIS_TOP_Z,
    TRELLIS_X,
    WALL_FACES,
    point_mm,
)

Obj = bpy.types.Object
Materials = dict[str, bpy.types.Material]
XYZ = tuple[int, int, int]

HATCH_BOTTOM, HATCH_TOP = 720, 1100
SOUTH_HATCH = (680, 1270, 9460)
EAST_HATCH = (1250, 8500, 8010)
PROFILE_TAG_Z = 555
PROFILE_TAG_X = tuple(range(0, 10001, 1000))
PROFILE_TAG_Y = tuple(range(0, 8001, 1000))
MOUNT_TAG_Y = -650
MOUNT_TAG_X = 70
TILE_TAG_Z = 13
GOLD_TOP = 28
LOW_TAG_Z = 290

PAINT = {
    "stone": (0.36, 0.33, 0.26),
    "joint": (0.17, 0.16, 0.13),
    "cedar": (0.22, 0.14, 0.07),
    "timber": (0.17, 0.21, 0.112),
    "woodshade": (0.088, 0.105, 0.067),
    "canvas": (0.18, 0.22, 0.15),
    "rim": (0.57, 0.209, 0.045),
    "planter": (0.24, 0.09, 0.047),
    "survey ceramic": (0.14, 0.052, 0.027),
    "survey seam": (0.082, 0.030, 0.012),
    "soil": (0.083, 0.052, 0.018),
    "slate": (0.074, 0.15, 0.143),
    "gold": (0.98, 0.58, 0.067),
    "survey": (0.76, 0.66, 0.36),
    "ink": (0.044, 0.040, 0.022),
    "plant": (0.13, 0.23, 0.065),
    "leaf": (0.27, 0.35, 0.067),
    "paint": (0.12, 0.29, 0.21),
    "jamb": (0.095, 0.32, 0.36),
    "masonry": (0.41, 0.335, 0.242),
    "mortar": (0.52, 0.45, 0.35),
    "wood": (0.24, 0.16, 0.091),
}


def palette(graybox: bool) -> Materials:
    values = PAINT.copy()
    if graybox:
        values.update(
            stone=(0.39, 0.38, 0.35),
            timber=(0.19, 0.23, 0.16),
            canvas=(0.24, 0.23, 0.20),
        )
    # Under the calibrated profile light the pottery colors are stable in range.
    # The flat material shaders render directly on opaque meshes and emit no light
    # into the scene. Other garden materials retain the ordinary diffuse lighting.
    stable_paints = {"gold", "survey", "ink", "rim", "survey ceramic", "survey seam"}
    return {
        name: g.material(
            f"Garden {name}",
            color,
            shader="emission" if name in stable_paints else "diffuse",
        )
        for name, color in values.items()
    }


def box(
    label: str,
    lower: XYZ,
    upper: XYZ,
    material: bpy.types.Material,
) -> Obj:
    xl, yl, zl = point_mm(lower)
    xh, yh, zh = point_mm(upper)
    vertices = [
        (xl, yl, zl),
        (xh, yl, zl),
        (xh, yh, zl),
        (xl, yh, zl),
        (xl, yl, zh),
        (xh, yl, zh),
        (xh, yh, zh),
        (xl, yh, zh),
    ]
    faces = [
        (3, 2, 1, 0),
        (4, 5, 6, 7),
        (0, 1, 5, 4),
        (1, 2, 6, 5),
        (2, 3, 7, 6),
        (3, 0, 4, 7),
    ]
    mesh = bpy.data.meshes.new(label)
    mesh.from_pydata(vertices, [], faces)
    obj = bpy.data.objects.new(label, mesh)
    obj.data.materials.append(material)
    bpy.context.scene.collection.objects.link(obj)
    return obj


def stamp(
    label: str,
    location: XYZ,
    size_mm: int,
    orientation: str,
    surface: bpy.types.Material,
) -> Obj:
    rotations = {
        "floor": (0.0, 0.0, 0.0),
        "south": (pi / 2, 0.0, 0.0),
        "east": (pi / 2, 0.0, pi / 2),
    }
    bpy.ops.object.text_add(
        location=point_mm(location),
        rotation=rotations[orientation],
    )
    obj = bpy.context.object
    obj.name = f"Painted survey text {label}"
    obj.data.align_x = "CENTER"
    obj.data.align_y = "CENTER"
    obj.data.size = size_mm / 1000
    obj.data.body = label
    obj.data.materials.append(surface)
    return obj


def paving(mat: Materials) -> None:
    box("Level stone paving", (-1500, -7300, -120), (11950, 9140, 0), mat["stone"])
    for x in range(-1000, 12000, 1000):
        box("North paving joint", (x - 4, -7220, 0), (x + 4, 9050, 4), mat["joint"])
    for y in range(-7000, 9000, 1000):
        box("East paving joint", (-1480, y - 4, 0), (11940, y + 4, 4), mat["joint"])


def floor_plate(label: str, x: int, y: int, mat: Materials) -> None:
    box(
        f"Paving survey mark {label}",
        (x - 177, y - 92, 5),
        (x + 177, y + 92, TILE_TAG_Z),
        mat["survey"],
    )
    stamp(label, (x, y, TILE_TAG_Z + 1), 145, "floor", mat["ink"])


def mount_datums(mat: Materials) -> None:
    for x in PROFILE_TAG_X:
        floor_plate(f"X{x // 1000}", x, MOUNT_TAG_Y, mat)
    for y in range(-5000, 0, 1000):
        floor_plate(f"Y{y // 1000}", MOUNT_TAG_X, y, mat)


def wall_plate(
    label: str,
    at: int,
    face: int,
    z: int,
    orientation: str,
    mat: Materials,
) -> None:
    if orientation == "south":
        lo = (at - 188, face - 10, z - 98)
        hi = (at + 188, face, z + 98)
        text_at = (at, face - 11, z)
    else:
        lo = (face, at - 188, z - 98)
        hi = (face + 10, at + 188, z + 98)
        text_at = (face + 11, at, z)
    box(f"Rectified datum plate {label}", lo, hi, mat["survey"])
    stamp(label, text_at, 151, orientation, mat["ink"])


def windbreaks(mat: Materials, detailed: bool) -> tuple[list[Obj], list[Obj]]:
    lo, south, hi = SOUTH_HATCH
    far_lo, east, far_hi = EAST_HATCH
    covers = ([], [])
    for z0, z1 in ((0, HATCH_BOTTOM), (HATCH_TOP, 1850)):
        covers[0].append(
            box(
                "South windbreak shutter",
                (-1400, south, z0),
                (11550, south + 45, z1),
                mat["canvas"],
            )
        )
        covers[1].append(
            box(
                "East windbreak shutter",
                (east - 45, -300, z0),
                (east, 8910, z1),
                mat["canvas"],
            )
        )

    for a, b in ((-1400, lo), (hi, 11550)):
        covers[0].append(
            box(
                "Hatch side wing",
                (a, south, HATCH_BOTTOM),
                (b, south + 45, HATCH_TOP),
                mat["canvas"],
            )
        )
    for a, b in ((-300, far_lo), (far_hi, 8910)):
        covers[1].append(
            box(
                "Hatch side wing",
                (east - 45, a, HATCH_BOTTOM),
                (east, b, HATCH_TOP),
                mat["canvas"],
            )
        )

    if detailed:
        for x in range(-1000, 11300, 470):
            for z0, z1 in ((10, HATCH_BOTTOM), (HATCH_TOP, 1830)):
                covers[0].append(
                    box(
                        "South windbreak stitching",
                        (x, south - 3, z0),
                        (x + 5, south - 1, z1),
                        mat["woodshade"],
                    )
                )
        for y in range(-120, 8600, 470):
            for z0, z1 in ((10, HATCH_BOTTOM), (HATCH_TOP, 1830)):
                covers[1].append(
                    box(
                        "East windbreak stitching",
                        (east + 1, y, z0),
                        (east + 3, y + 5, z1),
                        mat["woodshade"],
                    )
                )
        for z in (HATCH_BOTTOM - 22, HATCH_TOP):
            covers[0].append(
                box(
                    "South timber windbreak rail",
                    (-1380, south - 20, z),
                    (11520, south - 3, z + 22),
                    mat["cedar"],
                )
            )
            covers[1].append(
                box(
                    "East timber windbreak rail",
                    (east + 3, -280, z),
                    (east + 20, 8880, z + 22),
                    mat["cedar"],
                )
            )

    for at in PROFILE_TAG_X:
        wall_plate(f"X{at // 1000}", at, south, PROFILE_TAG_Z, "south", mat)
    for at in PROFILE_TAG_Y:
        wall_plate(f"Y{at // 1000}", at, east, PROFILE_TAG_Z, "east", mat)

    plugs = [
        box(
            "Closed south hatch",
            (lo, south - 17, 418),
            (hi, south - 13, HATCH_TOP + 20),
            mat["canvas"],
        ),
        box(
            "Closed east hatch",
            (east - 42, far_lo, HATCH_BOTTOM),
            (east, far_hi, HATCH_TOP),
            mat["canvas"],
        ),
    ]
    return covers[0] + covers[1], plugs


def trellis(world: Record, mat: Materials, detailed: bool) -> list[Obj]:
    earlier = set(bpy.context.scene.objects)
    left, right = TRELLIS_X
    near, far = WALL_FACES
    sides = [left, *(v for gap in world["openings"] for v in gap), right]
    for a, b in zip(sides[::2], sides[1::2], strict=True):
        panel = box(
            "Permanent trellis web",
            (a, near, 0),
            (b, far, TRELLIS_TOP_Z),
            mat["timber"],
        )
        panel.visible_shadow = False
        for r, s in ((a, a + 42), (b - 42, b)):
            box(
                "Contrasting trellis jamb",
                (r, near - 9, 0),
                (s, near - 1, TRELLIS_TOP_Z),
                mat["jamb"],
            ).visible_shadow = False
        if detailed:
            for x in range(a + 85, b - 52, 118):
                box(
                    "Trellis face stave",
                    (x, near - 8, 90),
                    (x + 8, near - 1, TRELLIS_TOP_Z - 42),
                    mat["woodshade"],
                ).visible_shadow = False
            box(
                "Trellis finial cap",
                (a, near - 10, TRELLIS_TOP_Z),
                (b, far + 10, TRELLIS_TOP_Z + 28),
                mat["cedar"],
            ).visible_shadow = False
    screened = [obj for obj in bpy.context.scene.objects if obj not in earlier]
    box(
        "Low datum rail at trellis", (-720, -190, 124), (11300, -165, 411), mat["cedar"]
    )
    for at in PROFILE_TAG_X:
        wall_plate(f"X{at // 1000}", at, -190, LOW_TAG_Z, "south", mat)

    return screened


def bed(world: Record, mat: Materials, detailed: bool) -> None:
    x0, x1 = world["east"]
    y0, y1 = world["north"]
    lower = box(
        "Terracotta planter body",
        (x0 + 25, y0 + 25, 0),
        (x1 - 25, y1 - 25, RIM_Z - 49),
        mat["survey ceramic"],
    )
    rim = (
        box(
            "Terracotta rim south edge",
            (x0, y0, RIM_Z - 90),
            (x1, y0 + 66, RIM_Z),
            mat["rim"],
        ),
        box(
            "Terracotta rim north edge",
            (x0, y1 - 66, RIM_Z - 90),
            (x1, y1, RIM_Z),
            mat["rim"],
        ),
        box(
            "Terracotta rim west edge",
            (x0, y0 + 66, RIM_Z - 90),
            (x0 + 66, y1 - 66, RIM_Z),
            mat["rim"],
        ),
        box(
            "Terracotta rim east edge",
            (x1 - 66, y0 + 66, RIM_Z - 90),
            (x1, y1 - 66, RIM_Z),
            mat["rim"],
        ),
    )
    soil = box(
        "Recessed bed soil",
        (x0 + 66, y0 + 66, RIM_Z - 62),
        (x1 - 66, y1 - 66, RIM_Z - 44),
        mat["survey seam"],
    )
    for part in (lower, *rim, soil):
        part.visible_shadow = False
    if detailed:
        for x in range(x0 + 180, x1 - 120, 166):
            box(
                "Inset front panel seam",
                (x, y0 + 23, 0),
                (x + 5, y0 + 24, RIM_Z - 72),
                mat["survey seam"],
            ).visible_shadow = False
        for y in range(y0 + 145, y1 - 102, 167):
            box(
                "Inset side panel seam",
                (x1 - 24, y, 0),
                (x1 - 23, y + 5, RIM_Z - 72),
                mat["survey seam"],
            ).visible_shadow = False


def mounts(world: Record, mat: Materials) -> None:
    for label, point in zip("ABCD", world["cameras"], strict=True):
        x, y = point
        cylinder(
            f"Camera socket {label}",
            point_mm((x, y, (GOLD_TOP - 5) // 2)),
            0.234,
            (GOLD_TOP - 5) / 1000,
            mat["slate"],
        )
        cylinder(
            f"Gold mount center {label}",
            point_mm((x, y, GOLD_TOP - 2)),
            0.060,
            0.004,
            mat["gold"],
        )
        stamp(label, (x, y - 142, GOLD_TOP - 3), 176, "floor", mat["survey"])


def fixed_garden(mat: Materials, detailed: bool) -> None:
    box(
        "Neighbor's garden boundary, north",
        (-2160, 8950, 0),
        (12480, 9160, 2530),
        mat["masonry"],
    )
    box(
        "Neighbor's garden boundary, west",
        (-2050, -1990, 0),
        (-1840, 11060, 2470),
        mat["masonry"],
    )
    if detailed:
        garden_backdrop(mat)
    box("Back garden wall", (-1420, 8380, 0), (11640, 8490, 1695), mat["timber"])
    box("Far wing of garden", (-1400, -420, 0), (-1290, 8420, 1560), mat["timber"])
    if not detailed:
        return
    for x in range(-900, 11200, 320):
        box("Garden wall boards", (x, 8368, 50), (x + 12, 8378, 1680), mat["woodshade"])
    box("Garden wall coping", (-1540, 8320, 1680), (11740, 8540, 1750), mat["cedar"])
    for y in range(600, 8040, 390):
        box(
            "Garden wall boards",
            (-1288, y, 50),
            (-1276, y + 14, 1540),
            mat["woodshade"],
        )


def garden_backdrop(mat: Materials) -> None:
    for z in range(680, 2460, 161):
        box(
            "North wall mortar seam",
            (-2160, 8947, z),
            (12480, 8949, z + 6),
            mat["mortar"],
        )
        box(
            "West wall mortar seam",
            (-1839, -1990, z),
            (-1837, 11060, z + 6),
            mat["mortar"],
        )
        shift = 245 if z % 2 else 0
        for x in range(-1965 + shift, 12060, 533):
            box(
                "Mortar head joint", (x, 8946, z), (x + 6, 8948, z + 161), mat["mortar"]
            )
        for y in range(-1800 + shift, 10700, 533):
            box(
                "Mortar head joint",
                (-1837, y, z),
                (-1835, y + 6, z + 161),
                mat["mortar"],
            )
    box("North wall coping", (-2260, 8910, 2525), (12540, 9205, 2580), mat["mortar"])
    box("West wall coping", (-2080, -2180, 2465), (-1789, 11130, 2520), mat["mortar"])

    for x, y in ((980, 8650), (10870, 8680), (-1650, 2800), (-1600, 7860)):
        cylinder(
            "Garden espalier stem", point_mm((x, y, 1320)), 0.058, 2.64, mat["wood"]
        )
        for dx, dy, z, width in (
            (-290, 0, 2230, 0.46),
            (210, -55, 2360, 0.52),
            (0, -55, 2510, 0.48),
            (175, 35, 2700, 0.42),
        ):
            bpy.ops.mesh.primitive_ico_sphere_add(
                subdivisions=2, radius=1, location=point_mm((x + dx, y + dy, z))
            )
            branch = bpy.context.object
            branch.name = "Espalier leaves behind planting zone"
            branch.scale = (width, 0.23, 0.31)
            branch.rotation_euler = (0.2, 0.5, dx / 460)
            branch.data.materials.append(mat["plant"] if dx < 0 else mat["leaf"])


def clutter(mat: Materials) -> None:
    for x, y in [
        (-810, 3900),
        (10700, 2050),
        (10930, 5310),
        (-800, -2780),
        (10820, -4550),
    ]:
        cylinder(
            "Garden ceramic pot", point_mm((x, y, 220)), 0.30, 0.44, mat["planter"]
        )
        for dx, dy, height in [
            (-142, 65, 756),
            (59, -89, 840),
            (151, 32, 702),
            (-37, -139, 782),
        ]:
            bpy.ops.mesh.primitive_ico_sphere_add(
                subdivisions=2, radius=1, location=point_mm((x + dx, y + dy, height))
            )
            leaf = bpy.context.object
            leaf.name = "Broad potted garden leaf"
            leaf.scale = (0.12, 0.14, 0.26)
            leaf.rotation_euler = (dx / 850, dy / 850, 0.5)
            leaf.data.materials.append(mat["leaf"])
    for x, y in [(-420, -5200), (10150, -2230), (10400, 7510), (-420, 6640)]:
        box(
            "Cedar garden bench seat",
            (x - 440, y - 180, 445),
            (x + 440, y + 180, 515),
            mat["cedar"],
        )
        for shift in (-330, 330):
            box(
                "Cedar garden bench leg",
                (x + shift - 42, y - 135, 0),
                (x + shift + 42, y + 135, 446),
                mat["woodshade"],
            )
    cylinder("Garden hose coil", (-0.405, 5.42, 0.08), 0.31, 0.16, mat["paint"])
