"""Millimeter-registered Blender fixtures for the café display counter."""

from math import pi

import bpy
from bpy.types import Material, Object

from spatial_benchmark.blender import geometry as g
from spatial_benchmark.blender.objects import cube, cylinder
from spatial_benchmark.dataset.cases.archives.archived_case_004_board_guide.layout import (
    BOARD_WIDTH,
    BOARDS,
    DIMPLE_X,
    GROOVES,
    GUIDE_EXTENT,
    GUIDE_Z,
    PIN,
    RAIL_TOP,
    SLAB,
    SUPPORT_TOP,
    VISOR_TOP,
    World,
)

Span = tuple[int, int]
PALETTE = {
    "counter": (0.47, 0.335, 0.22),
    "channel": (0.17, 0.108, 0.065),
    "visor": (0.24, 0.167, 0.112),
    "wall": (0.47, 0.45, 0.37),
    "guide": (0.065, 0.245, 0.45),
    "rail": (0.16, 0.12, 0.11),
    "bronze": (0.79, 0.43, 0.085),
    "screw": (0.065, 0.075, 0.082),
    "plaque": (0.12, 0.135, 0.14),
    "letter": (0.88, 0.84, 0.69),
    "stoneware": (0.49, 0.50, 0.43),
    "paper": (0.51, 0.40, 0.27),
    "dark pottery": (0.17, 0.20, 0.16),
}


def mm(point: tuple[float, ...]) -> tuple[float, ...]:
    return tuple(value / 1000 for value in point)


def box(name: str, x: Span, y: Span, z: Span, mat: Material, bevel: int = 0) -> Object:
    spans = (x, y, z)
    return cube(
        name,
        mm(tuple((lo + hi) / 2 for lo, hi in spans)),
        mm(tuple(hi - lo for lo, hi in spans)),
        mat,
        bevel / 1000,
    )


def spot(
    name: str, p: tuple[int, int, int], r: int, length: int, mat: Material
) -> Object:
    return cylinder(name, mm(p), r / 1000, length / 1000, mat)


def text(
    label: str, p: tuple[int, int, int], size_mm: int, mat: Material, *, plan: bool
) -> None:
    curve = bpy.data.curves.new(label, type="FONT")
    curve.body = label
    curve.align_x = "CENTER"
    curve.align_y = "CENTER"
    curve.size = size_mm / 1000
    obj = bpy.data.objects.new(label, curve)
    bpy.context.collection.objects.link(obj)
    obj.location = mm(p)
    obj.rotation_euler = (0, 0, pi) if plan else (pi / 2, 0, 0)
    curve.materials.append(mat)


def counter_support(mats: dict[str, Material]) -> None:
    width = (-1010, 990)
    box("Solid counter foundation", width, (-285, 694), (-40, 106), mats["counter"])
    marks = [(-285, GROOVES[0] - 18)]
    marks.extend((a + 18, b - 18) for a, b in zip(GROOVES, GROOVES[1:]))
    marks.append((GROOVES[-1] + 18, 694))
    for i, bounds in enumerate(marks):
        box(f"Counter strip {i}", width, bounds, (106, SUPPORT_TOP), mats["counter"])
    for i, y in enumerate(GROOVES):
        box(
            f"Parallel groove {i + 1}",
            width,
            (y - 18, y + 18),
            (98, 106),
            mats["channel"],
        )
    box(
        "Fixed customer-side visor",
        width,
        (-278, -251),
        (178, VISOR_TOP),
        mats["visor"],
        2,
    )
    box("Visor support", width, (-277, -252), (120, 179), mats["visor"])
    for x in (-87, 97):
        screw = spot("Fixed front screw", (x, -280, 248), 9, 6, mats["screw"])
        screw.rotation_euler.x = pi / 2
        screw.visible_shadow = False


def board_material(name: str) -> tuple[Material, Material, Material]:
    board = BOARDS[name]
    colors = (board.face, board.edge, board.grain)
    face, edge, grain = (
        g.material(
            f"{name} {key}", tuple((c / 255) ** 2.2 for c in rgb), shader="diffuse"
        )
        for key, rgb in zip(("face", "edge", "grain"), colors, strict=True)
    )
    return face, edge, grain


def board_solids(world: World, mats: dict[str, Material]) -> None:
    for name, depth in zip(world.front_to_back, GROOVES, strict=True):
        board = BOARDS[name]
        face, edge, grain = board_material(name)
        left, right = board.x
        low, high = board.z
        front, back = depth - BOARD_WIDTH // 2, depth + BOARD_WIDTH // 2
        obj = box(f"{name} hardwood outline", board.x, (front, back), board.z, edge)
        obj.visible_shadow = False
        panel = box(
            f"{name} hardwood face",
            (left + 7, right - 7),
            (front - 1, front),
            (low + 7, high - 7),
            face,
        )
        panel.visible_shadow = False
        for i, z in enumerate(range(305, high - 27, 35), 1):
            strip = box(
                f"{name} grain {i}",
                (left + 12, right - 12),
                (front - 2, front - 1),
                (z, z + 2),
                grain,
            )
            strip.visible_shadow = False
        if name == "walnut":
            for title, radius, surface, offset in (
                ("Cord eye brass liner", 21, mats["bronze"], 2),
                ("Cord eye inset", 12, mats["screw"], 4),
            ):
                stud = spot(title, (DIMPLE_X, front - offset, 467), radius, 3, surface)
                stud.rotation_euler.x = pi / 2
                stud.visible_shadow = False


def guide(world: World, mats: dict[str, Material]) -> None:
    early, late = (value + world.guide_shift for value in GUIDE_EXTENT)
    cavities = world.openings()
    ordered = tuple(cavities.values())
    blocks = [(early, ordered[0][0])]
    blocks.extend((a[1], b[0]) for a, b in zip(ordered, ordered[1:]))
    blocks.append((ordered[-1][1], late))
    box("Guide lower rail", SLAB, (early, late), (SUPPORT_TOP, RAIL_TOP), mats["rail"])
    for i, y in enumerate(blocks):
        box(f"Guide upper block {i}", SLAB, y, GUIDE_Z, mats["guide"])
    for letter, (low, high) in cavities.items():
        cy = (low + high) // 2
        x = SLAB[1] + 30
        box(
            f"Recessed nameplate {letter}",
            (x - 19, x + 19),
            (cy - 25, cy + 25),
            (SUPPORT_TOP, 126),
            mats["plaque"],
            2,
        )
        text(letter, (x, cy, 127), 31, mats["letter"], plan=True)
    spot("Large fixed brass pin", (*PIN, 137), 27, 30, mats["bronze"])
    for index, y in enumerate(GROOVES, 1):
        spot(f"Brass dimple {index}", (DIMPLE_X, y, 109), 9, 5, mats["bronze"])
    box(
        "Customer edge plate",
        (330 - 333, 330),
        (-206, -165),
        (120, 127),
        mats["plaque"],
        2,
    )
    text("CUSTOMER EDGE", (163, -186, 128), 26, mats["letter"], plan=True)


def decor(mats: dict[str, Material], extra: bool, overhead: bool) -> list[str]:
    names = []
    if not overhead:
        box(
            "Warm plaster counter wall",
            (-2000, 2000),
            (715, 745),
            (0, 1800),
            mats["wall"],
        )
        box(
            "Back counter rail", (-1020, 1010), (685, 715), (125, 347), mats["visor"], 4
        )
    if extra and not overhead:
        for label, x, z in (("COFFEE", -604, 620), ("TODAY", 632, 589)):
            frame = box(
                f"Wall card frame {label}",
                (x - 82, x + 82),
                (700, 716),
                (z - 44, z + 44),
                mats["visor"],
                3,
            )
            box(
                f"Wall card {label}",
                (x - 75, x + 75),
                (695, 704),
                (z - 37, z + 37),
                mats["stoneware"],
            )
            text(label, (x, 694, z), 21, mats["plaque"], plan=False)
            names.append(frame.name)
        for i in range(3):
            x = -590 + i * 128
            cup = spot(
                f"Rear stoneware cup {i + 1}", (x, 650, 151), 48, 73, mats["stoneware"]
            )
            cup.visible_shadow = False
            spot(f"Rear cup rim {i + 1}", (x, 650, 188), 46, 8, mats["dark pottery"])
            names.append(cup.name)
        folio = box(
            "Folded kraft food menu",
            (528, 710),
            (645, 675),
            (130, 254),
            mats["paper"],
            2,
        )
        folio.rotation_euler.x = -0.2
        names.append(folio.name)
    if extra and overhead:
        for x, y, r, name in (
            (-510, 625, 35, "Stacked saucers"),
            (-590, 618, 47, "Espresso saucer"),
            (95, 638, 24, "Small stoneware ramekin"),
        ):
            names.append(spot(name, (x, y, 131), r, 18, mats["stoneware"]).name)
    return names
