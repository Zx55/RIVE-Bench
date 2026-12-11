"""Physical bench, trays, spring, and removable scraper guard."""

from collections.abc import Mapping
from math import cos, sin, sqrt, tau
from typing import TypeAlias

import bpy
from bpy.types import Material, Object

from spatial_benchmark.blender.geometry import material
from spatial_benchmark.blender.materials import wood_material
from spatial_benchmark.blender.objects import cube, cylinder

from .layout import (
    ARM_BEND_Y,
    ARM_WIDTH,
    ARM_Z,
    BIN_DEPTH,
    BIN_RIM_Z,
    BINS,
    BLADE_BOTTOM,
    BLADE_DEPTH,
    BLADE_Y,
    COVER_UNDERSIDE,
    COVER_X,
    COVER_Y,
    RAIL_ENDS,
    RAIL_Y,
    RAIL_Z,
    SPRING_FIXED,
    SPRING_TURNS,
    SPRING_WIRE_LENGTH,
    WIRE_RADIUS,
    Installation,
    at_height,
    blade,
)

Surfaces: TypeAlias = Mapping[str, Material]
Vec: TypeAlias = tuple[float, float, float]


def surfaces(styled: bool) -> dict[str, Material]:
    colors = {
        "bench": (0.39, 0.23, 0.12),
        "chassis": (0.40, 0.33, 0.235),
        "well": (0.090, 0.091, 0.081),
        "track": (0.10, 0.13, 0.130),
        "rod": (0.30, 0.35, 0.36),
        "steel": (0.56, 0.60, 0.598),
        "spring": (0.60, 0.58, 0.50),
        "shoe": (0.51, 0.21, 0.047),
        "arm": (0.075, 0.095, 0.091),
        "blade": (0.24, 0.081, 0.026),
        "hood": (0.038, 0.055, 0.056),
        "hardware": (0.23, 0.27, 0.25),
        "paper": (0.72, 0.65, 0.48),
        "ink": (0.027, 0.031, 0.023),
        "bluecase": (0.09, 0.17, 0.183),
        "redcase": (0.40, 0.118, 0.082),
        "rag": (0.63, 0.564, 0.40),
        "A": (0.22, 0.29, 0.24),
        "B": (0.27, 0.254, 0.193),
        "C": (0.27, 0.32, 0.335),
        "D": (0.298, 0.266, 0.231),
    }
    result = {key: material(key, rgb, shader="diffuse") for key, rgb in colors.items()}
    if styled:
        result["bench"] = wood_material()
    return result


def block(
    name: str,
    x: float,
    y: float,
    z: float,
    sx: float,
    sy: float,
    sz: float,
    surface: Material,
    bevel: float = 0.001,
) -> Object:
    return cube(name, at_height(x, y, z), (sx / 1000, sy / 1000, sz), surface, bevel)


def screw(prop: str, x: float, y: float, z: float, r: float, mat: Surfaces) -> None:
    cylinder(prop, at_height(x, y, z), r, 0.0016, mat["steel"])
    slot = block(
        prop + " slot", x, y, z + 0.00095, r * 1540, r * 320, 0.0004, mat["ink"], 0
    )
    slot.rotation_euler.z = 0.34


def frame(mat: Surfaces) -> None:
    for i, hy in enumerate((-43, 103, 249, 395, 541, 687)):
        block(
            f"Workbench plank {i}",
            445,
            hy,
            0.780,
            1230,
            145.2,
            0.043,
            mat["bench"],
            0.002,
        )
    block("Recess base", 445, 364, 0.807, 676, 329, 0.015, mat["well"])
    block(
        "Chassis rear flange", 445, 126, 0.828, 870, 140, 0.052, mat["chassis"], 0.004
    )
    block(
        "Chassis front flange", 445, 537, 0.830, 870, 46, 0.050, mat["chassis"], 0.004
    )
    for label, hx in (("left", 63), ("right", 827)):
        block(
            f"Chassis {label} side",
            hx,
            338,
            0.828,
            106,
            415,
            0.050,
            mat["chassis"],
            0.004,
        )
    for idx, (x, y) in enumerate(((42, 92), (848, 92), (42, 534), (848, 534))):
        screw(f"Chassis screw {idx}", x, y, 0.855, 0.0047, mat)


def spring(shoe: int, mat: Surfaces) -> dict[str, float]:
    left, right = SPRING_FIXED, shoe - 19
    span = (right - left) / 1000
    radius = sqrt(SPRING_WIRE_LENGTH**2 - span**2) / (tau * SPRING_TURNS)
    turns = SPRING_TURNS * 40
    coords = []
    for j in range(turns + 1):
        theta = j * SPRING_TURNS * tau / turns
        coords.append(
            at_height(
                left + (right - left) * j / turns,
                RAIL_Y + radius * 1000 * cos(theta),
                RAIL_Z + radius * sin(theta),
            )
        )
    data = bpy.data.curves.new("Return spring helix", "CURVE")
    data.dimensions = "3D"
    data.bevel_depth = WIRE_RADIUS
    data.bevel_resolution = 3
    data.use_fill_caps = True
    wire = data.splines.new("POLY")
    wire.points.add(len(coords) - 1)
    for vertex, xyz in zip(wire.points, coords, strict=True):
        vertex.co = (*xyz, 1)
    spring_obj = bpy.data.objects.new("Steel return spring", data)
    bpy.context.collection.objects.link(spring_obj)
    spring_obj.data.materials.append(mat["spring"])

    return {
        "wire_center_length_m": SPRING_WIRE_LENGTH,
        "axial_pitch_mm": span * 1000 / SPRING_TURNS,
        "wire_radius_mm": WIRE_RADIUS * 1000,
        "helix_radius_mm": radius * 1000,
    }


def bar(
    name: str,
    left: float,
    right: float,
    y: float,
    z: float,
    radius: float,
    surface: Material,
) -> Object:
    obj = cylinder(
        name,
        at_height((left + right) / 2, y, z),
        radius,
        (right - left) / 1000,
        surface,
    )
    obj.rotation_euler.y = tau / 4
    return obj


def guide(shoe: int, mat: Surfaces) -> dict[str, float]:
    x0, x1 = RAIL_ENDS
    center = (x0 + x1) / 2
    block(
        "Guide slot base",
        center,
        RAIL_Y,
        0.877,
        x1 - x0 + 37,
        52,
        0.015,
        mat["track"],
        0.003,
    )
    for tag, y in (("rear", RAIL_Y - 20), ("front", RAIL_Y + 20)):
        block(
            f"Travel slot {tag} edge",
            center,
            y,
            0.893,
            x1 - x0 + 32,
            5,
            0.020,
            mat["hardware"],
        )
    bar("Fixed linear guide rod", x0, x1, RAIL_Y, RAIL_Z, 0.005, mat["rod"])
    for name, x, bevel in (("Square end", x0, 0.001), ("Rounded end", x1, 0.008)):
        block(name, x, RAIL_Y, 0.904, 24, 39, 0.043, mat["hardware"], bevel)
        screw(name + " fixed screw", x, RAIL_Y, 0.9265, 0.0075, mat)
    block(
        "Fixed spring collar",
        SPRING_FIXED - 2.5,
        RAIL_Y,
        RAIL_Z,
        5,
        28,
        0.029,
        mat["rod"],
    )
    block("Bronze shoe", shoe, RAIL_Y, RAIL_Z, 36, 33, 0.037, mat["shoe"], 0.003)
    for label, offset in (("rear", -9), ("front", 9)):
        screw(f"Moving shoe {label} screw", shoe, RAIL_Y + offset, 0.933, 0.0055, mat)
    block("Detent bar", center, RAIL_Y - 33, 0.867, 510, 8, 0.006, mat["rod"], 0.001)
    for x in (265, 390, 538):
        cylinder(
            "Index hole", at_height(x, RAIL_Y - 33, 0.8702), 0.0027, 0.0007, mat["ink"]
        )
    block(
        "Installed indexing pin lug",
        shoe,
        RAIL_Y - 22,
        0.890,
        8,
        22,
        0.008,
        mat["hardware"],
        0.001,
    )
    cylinder(
        "Installed stop pin",
        at_height(shoe, RAIL_Y - 33, 0.883),
        0.003,
        0.025,
        mat["steel"],
    )
    return spring(shoe, mat)


def label(letter: str, x: float, y: float, z: float, surface: Material) -> None:
    data = bpy.data.curves.new(f"Label {letter}", "FONT")
    data.body = letter
    data.size = 0.022
    data.align_x = "CENTER"
    data.align_y = "CENTER"
    obj = bpy.data.objects.new(data.name, data)
    obj.location = at_height(x, y, z)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(surface)


def bins(mat: Surfaces) -> None:
    y0, y1 = BIN_DEPTH
    for key, (x0, x1) in BINS.items():
        middle = (x0 + x1) / 2
        color = mat[key]
        block(
            f"Bin {key} floor",
            middle,
            (y0 + y1) / 2,
            0.819,
            x1 - x0 + 10,
            y1 - y0 + 10,
            0.006,
            color,
        )
        for side, x in (("left", x0 - 2.5), ("right", x1 + 2.5)):
            block(
                f"Bin {key} {side} rim",
                x,
                (y0 + y1) / 2,
                BIN_RIM_Z - 0.022,
                5,
                y1 - y0 + 10,
                0.044,
                color,
                0,
            )
        for side, y in (("back", y0 - 2.5), ("front", y1 + 2.5)):
            block(
                f"Bin {key} {side} rim",
                middle,
                y,
                BIN_RIM_Z - 0.022,
                x1 - x0,
                5,
                0.044,
                color,
                0,
            )
        block(
            f"Bin {key} paper label",
            middle,
            y1 - 35,
            0.823,
            52,
            28,
            0.0014,
            mat["paper"],
        )
        label(key, middle, y1 - 35, 0.8238, mat["ink"])


def arm(spec: Installation, role: int, mat: Surfaces) -> None:
    shoe = spec.working if role == 1 else spec.service
    left, right = blade(spec, role)
    middle = (left + right) / 2
    reach = ARM_BEND_Y - (RAIL_Y + 9)
    block(
        "Rigid first arm segment",
        shoe,
        ARM_BEND_Y - reach / 2,
        ARM_Z,
        ARM_WIDTH,
        reach + 14,
        0.012,
        mat["arm"],
        0.002,
    )
    shift = abs(middle - shoe)
    block(
        "Rigid offset arm segment",
        (shoe + middle) / 2,
        ARM_BEND_Y,
        ARM_Z + 0.0008,
        shift + ARM_WIDTH,
        ARM_WIDTH,
        0.012,
        mat["arm"],
        0.002,
    )
    block(
        "Rigid scraper neck",
        middle,
        BLADE_Y - 19,
        ARM_Z - 0.006,
        ARM_WIDTH,
        BLADE_Y - ARM_BEND_Y + 2,
        0.024,
        mat["arm"],
        0.0015,
    )
    block(
        "Scraper clamp",
        middle,
        BLADE_Y - 13,
        0.898,
        right - left + 6,
        15,
        0.017,
        mat["hardware"],
        0.001,
    )
    block(
        "Brown scraping edge",
        middle,
        BLADE_Y - BLADE_DEPTH / 2,
        BLADE_BOTTOM + 0.0075,
        right - left,
        BLADE_DEPTH,
        0.015,
        mat["blade"],
        0,
    )
    for i, x in enumerate((left + 7, right - 7)):
        screw(f"Small scraper screw {i}", x, BLADE_Y - 13, 0.907, 0.0027, mat)


def guard(mat: Surfaces) -> None:
    x0, x1 = COVER_X
    y0, y1 = COVER_Y
    cy = (y0 + y1) / 2
    th = 0.009
    block(
        "Opaque guard roof",
        (x0 + x1) / 2,
        cy,
        COVER_UNDERSIDE + th / 2,
        x1 - x0,
        y1 - y0,
        th,
        mat["hood"],
        0.002,
    )
    for tag, x in (("left", x0 + 6), ("right", x1 - 6)):
        block(
            f"Guard {tag} support",
            x,
            cy,
            0.885,
            12,
            (y1 - y0) - 5,
            0.115,
            mat["hood"],
            0.0015,
        )
        for idx, y in enumerate((y0 + 13, y1 - 13)):
            screw(
                f"Guard {tag} captive screw {idx}",
                x + (-2 if tag == "right" else 2),
                y,
                0.951,
                0.0038,
                mat,
            )
