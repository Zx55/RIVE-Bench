"""Boards, real hinged cloth faces, and the two fitted layered chests."""

from math import cos, pi, radians, sin
from typing import TypeAlias

import bpy
from mathutils import Vector

from spatial_benchmark.blender import geometry as g
from spatial_benchmark.dataset.cases.case_013_guest_flat_quilt.interior import (
    Material,
    Palette,
    cylinder,
)
from spatial_benchmark.dataset.cases.case_013_guest_flat_quilt.layout import (
    BAY_X,
    DECK,
    HALL,
    LANDMARKS,
    OTHER_SPAN,
    SETUP,
    SLAT_SPANS,
    World,
)

Point: TypeAlias = tuple[float, float, float]
Marks: TypeAlias = dict[str, Point]


def plate(
    name: str, corners: tuple[Point, Point, Point, Point], color: Material
) -> bpy.types.Object:
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(corners, [], [(0, 1, 2, 3)])
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    obj.data.materials.append(color)
    return obj


def fabric(name: str, samples: list[Point], material: Material) -> None:
    cells = [
        (i * 7 + j, i * 7 + j + 1, (i + 1) * 7 + j + 1, (i + 1) * 7 + j)
        for i in range(6)
        for j in range(6)
    ]
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(samples, [], cells)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    obj.data.materials.append(material)


def textile(name: str, a: Point, b: Point, width: float, mat: Material) -> None:
    start, end = Vector(a), Vector(b)
    midpoint = (start + end) / 2
    length = (end - start).length
    sewn = g.block(name, tuple(midpoint), (width, width, length + 0.002), mat)
    sewn.rotation_euler = (end - start).to_track_quat("Z", "Y").to_euler()


def board(role: int, state: World, c: Palette) -> Marks:
    x, y, room = SETUP[role]
    g.block(
        f"{room} folding frame", (x, y, DECK - 0.058), (2.57, 2.57, 0.113), c["oak"]
    )
    for sx, sy in ((-1, -1), (-1, 1), (1, -1), (1, 1)):
        g.block(
            f"{room} folding table leg {sx, sy}",
            (x + 1.09 * sx, y + 1.08 * sy, 0.385),
            (0.11, 0.11, 0.77),
            c["oak"],
        )
    g.block(
        "Board leather pull",
        (x, y - 1.25, DECK + 0.018),
        (0.36, 0.077, 0.035),
        c["pull"],
    )
    for t in (-0.56, 0.56):
        g.block(
            "Board hinge",
            (x + t, y + 1.25, DECK + 0.014),
            (0.18, 0.065, 0.027),
            c["brass"],
        )

    marks = {
        "board_pull": (x, y - 1.25, DECK + 0.035),
        "hinge_left": (x - 0.56, y + 1.25, DECK + 0.027),
        "hinge_right": (x + 0.56, y + 1.25, DECK + 0.027),
    }
    for i, (dx, dy) in enumerate(((-1, -1), (-1, 1), (1, -1), (1, 1))):
        pt = (x + 1.244 * dx, y + 1.244 * dy, DECK + 0.004)
        cylinder(f"Board screw {i}", pt, 0.017, 0.008, c["chrome"])
        marks[f"board_screw_{i}"] = (*pt[:2], pt[2] + 0.004)
    if role == 1:
        corners = ((-1, -1), (-1, 1), (1, 1), (1, -1))
        shape = tuple((x + 1.2 * dx, y + 1.2 * dy, DECK + 0.010) for dx, dy in corners)
        plate("Quilt flat", shape, c["cloth"])
        for i, pt in enumerate(shape):
            marks[f"quilt_corner_{i}"] = pt
        for i in range(-9, 10):
            d = i * 0.12
            textile(
                "Quilt topstitched warp",
                (x + d, y - 1.2, DECK + 0.010),
                (x + d, y + 1.2, DECK + 0.010),
                0.0026,
                c["seam"],
            )
            textile(
                "Quilt topstitched weft",
                (x - 1.2, y + d, DECK + 0.010),
                (x + 1.2, y + d, DECK + 0.010),
                0.0026,
                c["seam"],
            )
        px, py = (int(v) / 1000 for v in state.patch)
        cylinder(
            "Round tan sewn border",
            (x + px, y + py, DECK + 0.015),
            0.059,
            0.009,
            c["lighttrim"],
        )
        cylinder(
            "Red quilt patch", (x + px, y + py, DECK + 0.021), 0.046, 0.006, c["patch"]
        )
        marks["patch"] = (x + px, y + py, DECK + 0.024)
        return marks

    side = state.width_side if role == 2 else state.length_side
    fold_angle = radians(54)
    half_lateral = 1.2 if role == 2 else 0.60

    def at(lateral: float, along: float, raised: bool, lift: float = 0) -> Point:
        signed = side * along if not raised else -side * along * cos(fold_angle)
        bend = 0.018 * sin(pi * along / 1.2) * cos(pi * lateral / (2 * half_lateral))
        z = DECK + 0.012 + lift + (along * sin(fold_angle) + bend if raised else 0)
        return (
            (x + signed, y + lateral, z) if role == 2 else (x + lateral, y + signed, z)
        )

    for raised in (False, True):
        state_name = "Raised" if raised else "Resting"
        for width, low, high, lift, material in (
            (half_lateral, 0.0, 1.20, 0.0, "cloth"),
            (0.974 * half_lateral, 0.035, 1.165, 0.006, "lining"),
        ):
            samples = [
                at(width * (i / 3 - 1), low + (high - low) * j / 6, raised, lift)
                for i in range(7)
                for j in range(7)
            ]
            fabric(f"{state_name} {material}", samples, c[material])
        for lat in (-0.96, -0.70, -0.36, 0, 0.36, 0.70, 0.96):
            for n in range(6):
                textile(
                    f"{state_name} stitched warp",
                    at(lat * half_lateral, 0.037 + n * 0.187, raised, 0.009),
                    at(lat * half_lateral, 0.037 + (n + 1) * 0.187, raised, 0.009),
                    0.0039 if abs(lat) < 0.95 else 0.008,
                    c["cloth_stitch"],
                )
        for along in (0.09, 0.24, 0.45, 0.66, 0.87, 1.08):
            for n in range(6):
                textile(
                    f"{state_name} stitched weft",
                    at(half_lateral * (-0.96 + 0.32 * n), along, raised, 0.009),
                    at(half_lateral * (-0.96 + 0.32 * (n + 1)), along, raised, 0.009),
                    0.0058,
                    c["cloth_stitch"],
                )
        bound_c = c["gold"] if raised else c["cloth"]
        textile(
            f"{state_name} free hem",
            at(-half_lateral, 1.20, raised, 0.009),
            at(half_lateral, 1.20, raised, 0.009),
            0.028,
            bound_c,
        )
        marks[f"{state_name.casefold()}_free_hem"] = at(0, 1.2, raised, 0.014)
    textile(
        "Central fold seam",
        at(-half_lateral, 0, False, 0.014),
        at(half_lateral, 0, False, 0.014),
        0.012,
        c["seam"],
    )
    marks["fold_seam_left"] = at(-half_lateral * 0.87, 0, False, 0.018)
    marks["fold_seam_right"] = at(half_lateral * 0.87, 0, False, 0.018)
    patchx, patchy = (v / 1000 for v in state.patch)
    if role == 2:
        offset, depth = patchy, patchx
    else:
        offset, depth = state.width_side * (abs(patchx) - 0.6), patchy
    marks["covered_patch"] = at(offset, abs(depth), side * depth < 0, -0.002)
    return marks


def runner(cx: float, cy: float, index: int, c: Palette) -> Marks:
    tint = c["rugleft" if index == 0 else "rugright"]
    g.block(f"Runner {index}", (cx, cy - 1.44, 0.025), (0.86, 1.69, 0.031), tint)
    for j in range(11):
        yy = cy - 0.73 - j * 0.140
        if index == 0:
            textile(
                "Runner teal broken gold stripe",
                (cx - 0.395, yy, 0.043),
                (cx + 0.395, yy, 0.043),
                0.010,
                c["stripes"],
            )
        else:
            for sign in (-1, 1):
                textile(
                    "Runner ochre chevron",
                    (cx - 0.395 * sign, yy - 0.108, 0.043),
                    (cx, yy + 0.028, 0.043),
                    0.012,
                    c["stripes"],
                )
    return {f"runner_{index}": (cx, cy - 2.14, 0.044)}


def tray(cx: float, cy: float, z: float, heading: int, name: str, c: Palette) -> Marks:
    g.block(f"{name} opaque cover", (cx, cy, z), (1.300, 1.260, 0.064), c["outer_tray"])
    for d in (-0.628, 0.628):
        g.block(
            f"{name} enclosing side rail x",
            (cx + d, cy, z - 0.036),
            (0.044, 1.257, 0.108),
            c["outer_tray"],
        )
    for d in (-0.6175, 0.6175):
        g.block(
            f"{name} enclosing side rail y",
            (cx, cy + d, z - 0.034),
            (1.214, 0.028, 0.108),
            c["outer_tray"],
        )
    g.block(
        f"{name} recessed tray floor",
        (cx, cy, z - 0.080),
        (1.281, 1.256, 0.012),
        c["outer_tray"],
    )
    g.block(f"{name} panel", (cx, cy, z + 0.034), (1.20, 1.20, 0.004), c["outer_tray"])
    for d in (-1, 1):
        g.block(
            f"{name} inner lip x",
            (cx + d * 0.604, cy, z + 0.038),
            (0.012, 1.21, 0.015),
            c["lip"],
        )
        g.block(
            f"{name} inner lip y",
            (cx, cy + d * 0.604, z + 0.038),
            (1.21, 0.012, 0.015),
            c["lip"],
        )
    for off in (-0.37, 0.37):
        g.block(
            f"{name} brass hinge",
            (cx + off, cy + heading * 0.625, z + 0.041),
            (0.16, 0.057, 0.018),
            c["brass"],
        )
    g.block(
        f"{name} leather pull",
        (cx, cy - heading * 0.62, z + 0.053),
        (0.35, 0.060, 0.043),
        c["pull"],
    )
    return {
        f"{name}_pull": (cx, cy - heading * 0.62, z + 0.075),
        f"{name}_hinge_left": (cx - 0.37, cy + heading * 0.625, z + 0.050),
        f"{name}_hinge_right": (cx + 0.37, cy + heading * 0.625, z + 0.050),
    }


def label(at: Point, text: str, c: Palette) -> None:
    x, y, z = at
    g.block(
        f"Slat {text} brass label", (x, y, z + 0.003), (0.105, 0.104, 0.007), c["paper"]
    )
    font = bpy.data.curves.new(f"Engraved {text}", type="FONT")
    font.body = text
    font.align_x = "CENTER"
    font.align_y = "CENTER"
    font.size = 0.084
    font.extrude = 0.0001
    obj = bpy.data.objects.new(f"Slat {text} letter", font)
    bpy.context.scene.collection.objects.link(obj)
    obj.location = (x, y, z + 0.0075)
    obj.data.materials.append(c["ink"])


def layers(
    cx: float, cy: float, role: int, state: World, index: int, c: Palette
) -> Marks:
    layer, spans = (
        (state.across, state.upper_spans) if role == 6 else (state.along, SLAT_SPANS)
    )
    z = 0.614 if role == 6 else 0.455
    mark_top = z + (0.048 if role == 6 else 0.043) / 2
    if role == 6:
        g.block(
            f"Bay {index} opaque upper assembly liner",
            (cx, cy, z - 0.052),
            (1.196, 1.196, 0.019),
            c["chest"],
        )
    if role == 7:
        g.block(
            f"Bay {index} cedar lower floor",
            (cx, cy, z - 0.077),
            (1.196, 1.196, 0.021),
            c["oak"],
        )
    marks = {}
    for n, (sx, sy) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):
        pt = (cx + sx * 0.573, cy + sy * 0.573, mark_top - 0.012)
        cylinder(
            f"Bay {index} exposed liner corner fitting {n}",
            pt,
            0.021,
            0.024,
            c["brass"],
        )
        marks[f"bay_{index}_liner_{n}"] = (*pt[:2], mark_top)
    for name, (lo, hi) in zip(layer, spans, strict=True):
        a, b = lo / 1000, hi / 1000
        span = (OTHER_SPAN[1] - OTHER_SPAN[0]) / 1000
        center = (a + b) / 2
        dx, dy = (center, 0) if role == 6 else (0, center)
        dims = (b - a, span, 0.048) if role == 6 else (span, b - a, 0.043)
        g.block(
            f"Bay {index} slat {name}", (cx + dx, cy + dy, z), dims, c[f"slat{name}"]
        )
        top = z + dims[2] / 2
        label((cx + dx, cy + dy, top), name, c)
        marks[f"bay_{index}_{name}_label"] = (cx + dx, cy + dy, top + 0.008)
        # Physical top corners are saved for ray tests and independent pixel annotation.
        for i, (sx, sy) in enumerate(((-1, -1), (-1, 1), (1, 1), (1, -1))):
            marks[f"bay_{index}_{name}_corner_{i}"] = (
                cx + dx + sx * dims[0] / 2,
                cy + dy + sy * dims[1] / 2,
                top,
            )
    return marks


def chests(role: int, state: World, c: Palette) -> Marks:
    marks = {}
    _, cy = HALL
    for index, cx in enumerate(BAY_X):
        marks.update(runner(cx, cy, index, c))
        for d in (-1, 1):
            g.block(
                f"Bay {index} closed sides",
                (cx + d * 0.692, cy, 0.380),
                (0.115, 1.49, 0.759),
                c["chest"],
            )
            g.block(
                f"Bay {index} cross rails",
                (cx, cy + d * 0.680, 0.385),
                (1.36, 0.089, 0.770),
                c["chest"],
            )
        for off in (-0.52, 0.52):
            for side in (-1, 1):
                g.block(
                    f"Bay {index} docking guide",
                    (cx + off, cy + 0.642 * side, 0.776),
                    (0.16, 0.018, 0.058),
                    c["brass"],
                )
        for i, (dx, dy) in enumerate(LANDMARKS):
            pt = (cx + dx / 1000, cy + dy / 1000, 0.783)
            cylinder(f"Bay {index} fastening {i}", pt, 0.023, 0.009, c["brass"])
            marks[f"bay_{index}_fastener_{i}"] = (*pt[:2], pt[2] + 0.006)
        if role == 4:
            g.block(
                f"Bay {index} closed transit dust cover",
                (cx, cy, 0.740),
                (1.282, 1.267, 0.030),
                c["chest"],
            )
            if index == state.bay:
                cy_before = cy - 1.58
                g.block(
                    "Wheeled laundry cart platform",
                    (cx, cy_before, 0.27),
                    (1.19, 1.16, 0.07),
                    c["oak"],
                )
                tray(cx, cy_before, 0.372, 1, "Transit tray", c)
                marks["transit_tray"] = (cx, cy_before, 0.410)
        elif role == 5:
            marks.update(tray(cx, cy, 0.840, state.headings[index], f"bay_{index}", c))
            for i, (sx, sy) in enumerate(((-1, -1), (-1, 1), (1, 1), (1, -1))):
                marks[f"bay_{index}_inner_corner_{i}"] = (
                    cx + sx * 0.600,
                    cy + sy * 0.600,
                    0.876,
                )
        else:
            marks.update(layers(cx, cy, role, state, index, c))
    return marks
