"""Construct and inspect the covered feeder, independent gravity guides, and receivers."""

from __future__ import annotations

from collections.abc import Callable
from itertools import product
from math import cos, pi, sin
from pathlib import Path
from random import Random
from typing import Self

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

from spatial_benchmark.blender import geometry as g
from spatial_benchmark.blender.objects import area, cube
from spatial_benchmark.dataset.authoring.spec import (
    Capture,
    CaptureSession,
    Record,
    RenderedCapture,
    RenderRequest,
)
from spatial_benchmark.dataset.case import RenderPreset
from spatial_benchmark.dataset.cases.case_034_gravity_test_stand.layout import (
    CONTROLS,
    FRAME,
    GEOMETRY,
    PREP_X,
    PROFILE_HEIGHT,
    PROFILE_WIDTH,
    STATES,
    Point,
    State,
    deck_z,
    disposition,
    framing,
    turn,
)

Scene, Obj, Material = bpy.types.Scene, bpy.types.Object, bpy.types.Material
Color = tuple[float, float, float]
Mats = dict[str, Material]

PALETTE = {
    "wall": (0.41, 0.47, 0.43),
    "floor": (0.25, 0.27, 0.23),
    "joint": (0.14, 0.155, 0.14),
    "trim": (0.15, 0.19, 0.18),
    "peg": (0.30, 0.23, 0.14),
    "wood": (0.43, 0.29, 0.16),
    "edge": (0.29, 0.174, 0.079),
    "graphite": (0.052, 0.066, 0.067),
    "cup": (0.155, 0.23, 0.27),
    "panel": (0.293, 0.344, 0.326),
    "mat": (0.091, 0.116, 0.114),
    "steel": (0.39, 0.43, 0.43),
    "cyan": (0.029, 0.32, 0.32),
    "ochre": (0.56, 0.29, 0.041),
    "yellow": (0.91, 0.55, 0.034),
    "red": (0.62, 0.062, 0.029),
    "paper": (0.86, 0.81, 0.65),
    "ink": (0.018, 0.024, 0.025),
    "clutter": (0.19, 0.24, 0.33),
}


def surface(name: str, value: Color, detailed: bool) -> Material:
    result = g.material(name, value, shader="diffuse")
    if not detailed or name not in {
        "wall",
        "floor",
        "wood",
        "edge",
        "peg",
        "panel",
        "mat",
        "steel",
    }:
        return result

    tree = result.node_tree
    coordinates = tree.nodes.new("ShaderNodeTexCoord")
    noise = tree.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 46 if name == "floor" else 16
    noise.inputs["Detail"].default_value = 3
    if name in {"wood", "edge"}:
        grain = tree.nodes.new("ShaderNodeVectorMath")
        grain.operation = "MULTIPLY"
        grain.inputs[1].default_value = (0.38, 5.5, 4)
        tree.links.new(coordinates.outputs["Object"], grain.inputs[0])
        tree.links.new(grain.outputs["Vector"], noise.inputs["Vector"])
    else:
        tree.links.new(coordinates.outputs["Object"], noise.inputs["Vector"])
    variation = tree.nodes.new("ShaderNodeValToRGB")
    variation.color_ramp.elements[0].color = (*(c * 0.73 for c in value), 1)
    variation.color_ramp.elements[1].color = (*(c * 1.16 for c in value), 1)
    diffuse = tree.nodes["Diffuse BSDF"]
    tree.links.new(noise.outputs["Fac"], variation.inputs["Fac"])
    tree.links.new(variation.outputs["Color"], diffuse.inputs["Color"])
    bump = tree.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.14
    bump.inputs["Distance"].default_value = 0.006
    tree.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    tree.links.new(bump.outputs["Normal"], diffuse.inputs["Normal"])
    return result


class Kit:
    """Build named parts and retain object references for inspection and controls."""

    def __init__(self: Self, scene: Scene, detailed: bool) -> None:
        self.scene = scene
        self.detailed = detailed
        self.mats = {
            name: surface(name, value, detailed) for name, value in PALETTE.items()
        }
        self.parts: list[Obj] = []
        self.anchors: dict[str, tuple[Point, tuple[str, ...]]] = {}

    def group(
        self: Self, builder: Callable[[], None]
    ) -> tuple[list[Obj], dict[str, tuple[Point, tuple[str, ...]]]]:
        start = len(self.parts)
        self.anchors = {}
        builder()
        return self.parts[start:], self.anchors

    def mark(self: Self, key: str, p: Point, *tags: str) -> None:
        self.anchors[key] = p, tags

    def add(self: Self, obj: Obj, tag: str, material: str) -> Obj:
        obj["feature"] = tag
        obj.data.materials.clear()
        obj.data.materials.append(self.mats[material])
        self.parts.append(obj)
        return obj

    def mesh(
        self: Self,
        tag: str,
        material: str,
        points: list[Point],
        faces: list[tuple[int, ...]],
    ) -> Obj:
        data = bpy.data.meshes.new(tag)
        data.from_pydata(points, [], faces)
        data.update()
        result = bpy.data.objects.new(tag, data)
        self.scene.collection.objects.link(result)
        return self.add(result, tag, material)

    def box(
        self: Self,
        tag: str,
        material: str,
        lo: Point,
        hi: Point,
        *,
        yaw: int = 0,
        origin: Point = (0, 0, 0),
        bevel: float = 0.004,
    ) -> Obj:
        center = turn(tuple((a + b) / 2 for a, b in zip(lo, hi, strict=True)), yaw)
        at = tuple(a + b for a, b in zip(center, origin, strict=True))
        size = tuple(b - a for a, b in zip(lo, hi, strict=True))
        result = cube(tag, at, size, self.mats[material], bevel if self.detailed else 0)
        result.rotation_euler.z = yaw * pi / 2
        return self.add(result, tag, material)

    def tube(
        self: Self,
        tag: str,
        material: str,
        center: tuple[float, float],
        z0: float,
        z1: float,
        inner: float,
        outer: float,
    ) -> Obj:
        count = 36
        points = [
            (
                center[0] + radius * cos(2 * pi * i / count),
                center[1] + radius * sin(2 * pi * i / count),
                z,
            )
            for radius, z in ((outer, z0), (outer, z1), (inner, z0), (inner, z1))
            for i in range(count)
        ]
        faces = []
        for i in range(count):
            j = (i + 1) % count
            faces.extend(
                (
                    (i, j, count + j, count + i),
                    (count + i, count + j, 3 * count + j, 3 * count + i),
                    (2 * count + j, 2 * count + i, 3 * count + i, 3 * count + j),
                    (j, i, 2 * count + i, 2 * count + j),
                )
            )
        result = self.mesh(tag, material, points, faces)
        for index, polygon in enumerate(result.data.polygons):
            polygon.use_smooth = index % 4 in {0, 2}
        return result

    def print_label(self: Self, letter: str, at: Point, face: int, yaw: int) -> Obj:
        curve = bpy.data.curves.new(f"Cup {letter} ink", "FONT")
        curve.body = letter
        curve.align_x = "CENTER"
        curve.align_y = "CENTER"
        curve.size = 0.085
        result = bpy.data.objects.new(curve.name, curve)
        self.scene.collection.objects.link(result)
        result.location = turn(at, yaw)
        result.rotation_euler = (pi / 2, 0, (yaw + (2 if face > 0 else 0)) * pi / 2)
        return self.add(result, f"Cup {letter} ink", "ink")


def feeder(kit: Kit, state: State, opened: bool) -> None:
    origin = (PREP_X, 0, 1.15) if opened else tuple(FRAME["feeder_center"])
    yaw = 0 if opened else int(state["feeder_quarter_turns"])

    def box(tag: str, mat: str, lo: Point, hi: Point, bevel: float = 0.004) -> Obj:
        return kit.box(tag, mat, lo, hi, yaw=yaw, origin=origin, bevel=bevel)

    def location(point: Point) -> Point:
        return tuple(a + b for a, b in zip(turn(point, yaw), origin, strict=True))

    if not opened:
        box(
            "Opaque feeder hood",
            "panel",
            (-0.63, -0.63, 0.035),
            (0.63, 0.63, 0.29),
            0.009,
        )
        box("Feeder lid inset", "panel", (-0.574, -0.574, 0.29), (0.574, 0.574, 0.298))
        for x, y in product((-0.57, 0.57), repeat=2):
            box(
                "Feeder lid screw",
                "graphite",
                (x - 0.022, y - 0.022, 0.298),
                (x + 0.022, y + 0.022, 0.307),
            )
        for label, (x, y) in {
            "lid_nl": (-0.620, -0.620),
            "lid_nr": (0.620, -0.620),
            "lid_fl": (-0.620, 0.620),
            "lid_fr": (0.620, 0.620),
        }.items():
            kit.mark(label, location((x, y, 0.290)), "Opaque feeder hood")

    for x0, x1, y0, y1 in (
        (-0.655, -0.585, -0.655, 0.655),
        (0.585, 0.655, -0.655, 0.655),
        (-0.585, 0.585, -0.655, -0.585),
        (-0.585, 0.585, 0.585, 0.655),
    ):
        box("Square feeder chassis", "graphite", (x0, y0, 0), (x1, y1, 0.066))
    for y in (-0.44, 0.44):
        box(
            "Yellow handle riser",
            "yellow",
            (0.63, y - 0.055, 0.033),
            (0.73, y + 0.055, 0.391),
        )
    box(
        "Yellow fixed carry handle",
        "yellow",
        (0.68, -0.5, 0.377),
        (0.755, 0.5, 0.421),
        0.011,
    )
    kit.mark("handle", location((0.723, 0, 0.421)), "Yellow fixed carry handle")
    kit.mark(
        "handle_front", location((0.723, -0.46, 0.421)), "Yellow fixed carry handle"
    )
    kit.mark("handle_back", location((0.723, 0.46, 0.421)), "Yellow fixed carry handle")

    u, v = float(state["sleeve_u"]), float(state["sleeve_v"])
    for coordinate in (-0.30, 0.30):
        x, y, z = location((coordinate, v, 0))
        kit.tube("Bolted ferrule", "steel", (x, y), z + 0.049, z + 0.071, 0.082, 0.119)
        if coordinate != u:
            box(
                "Flush blanking cap",
                "steel",
                (coordinate - 0.067, v - 0.067, 0.043),
                (coordinate + 0.067, v + 0.067, 0.059),
            )
            kit.mark("cap", (x, y, z + 0.059), "Flush blanking cap")
            continue
        kit.tube("Red open drop sleeve", "red", (x, y), z, z + 0.183, 0.062, 0.087)
        kit.mark("sleeve", (x, y, z + 0.183), "Red open drop sleeve")
        kit.mark("sleeve_rim", (x + 0.074, y, z + 0.183), "Red open drop sleeve")

    for x in (-0.302, 0.302):
        box(
            "Slotted mounting rail",
            "steel",
            (x - 0.046, -0.585, 0.023),
            (x + 0.046, 0.198, 0.055),
        )
        box(
            "Slotted mounting rail",
            "steel",
            (x - 0.046, 0.382, 0.023),
            (x + 0.046, 0.585, 0.055),
        )
    for y in (0.09, 0.383):
        box("Sleeve crossmember", "steel", (-0.58, y, 0.023), (0.58, y + 0.102, 0.055))
    if opened:
        for number, (x, y) in enumerate(
            ((-0.62, -0.62), (0.62, -0.62), (0.62, 0.62), (-0.62, 0.62))
        ):
            kit.mark(
                f"frame_{number}", location((x, y, 0.066)), "Square feeder chassis"
            )


def prep_bench(kit: Kit) -> None:
    offset = (PREP_X, 0, 0)

    def box(tag: str, mat: str, lo: Point, hi: Point) -> Obj:
        return kit.box(tag, mat, lo, hi, origin=offset)

    box("Hardwood service bench", "wood", (-1.38, -0.82, 1.035), (1.38, 0.93, 1.15))
    for z in (1.058, 1.083, 1.108):
        box("Ply bench edge", "edge", (-1.37, -0.823, z), (1.37, -0.818, z + 0.005))
    for x, y in product((-1.26, 1.26), (-0.75, 0.84)):
        box(
            "Workshop bench leg",
            "graphite",
            (x - 0.045, y - 0.045, 0),
            (x + 0.045, y + 0.045, 1.035),
        )
    box("Workbench underrail", "graphite", (-1.25, -0.77, 0.82), (1.25, -0.72, 0.93))
    if kit.detailed:
        box("Tool board", "peg", (-1.05, 1.38, 1.52), (1.17, 1.442, 2.62))
        for x in (-0.80, -0.49, -0.23, 0.31, 0.66):
            box(
                "Tool board grip",
                "graphite",
                (x - 0.035, 1.33, 1.72),
                (x + 0.035, 1.38, 2.03),
            )
            box(
                "Tool board shank",
                "steel",
                (x - 0.012, 1.33, 2.03),
                (x + 0.012, 1.37, 2.21),
            )


def workshop(kit: Kit, clutter: bool) -> list[str]:
    kit.box("Concrete workshop floor", "floor", (-10, -6, -0.14), (7, 4, 0), bevel=0)
    kit.box("Workshop rear wall", "wall", (-10, 1.50, -0.1), (7, 1.63, 5.4), bevel=0)
    kit.box("Workshop skirting", "trim", (-10, 1.466, 0), (7, 1.50, 0.12))
    for z in (0.72, 1.28, 2.40, 2.94):
        kit.box(
            "Wall panel joint", "trim", (-10, 1.491, z), (7, 1.505, z + 0.008), bevel=0
        )
    for x in range(-9, 7):
        kit.box(
            "Concrete expansion joint",
            "joint",
            (x - 0.005, -6, -0.001),
            (x + 0.005, 1.5, 0.001),
            bevel=0,
        )
    for y in range(-4, 2):
        kit.box(
            "Concrete expansion joint",
            "joint",
            (-10, y - 0.005, -0.001),
            (7, y + 0.005, 0.001),
            bevel=0,
        )
    if kit.detailed:
        for x in (-6.40, -1.58, 1.55, 4.0):
            kit.box(
                "Wall panel upright",
                "trim",
                (x - 0.016, 1.475, 0.12),
                (x + 0.016, 1.5, 4.5),
            )
        kit.box(
            "Far service conduit", "steel", (-2.02, 1.447, 2.42), (2.62, 1.475, 2.449)
        )
        kit.box("Service junction", "trim", (1.40, 1.379, 2.349), (1.58, 1.47, 2.56))
        kit.box(
            "Receiver bench background",
            "graphite",
            (1.92, 0.67, 0.72),
            (3.16, 1.42, 0.80),
        )
        for x in (1.98, 3.06):
            kit.box(
                "Receiver bench leg", "graphite", (x, 0.71, 0), (x + 0.055, 0.78, 0.72)
            )

    if not clutter:
        return []

    result = []
    for name, material, lo, hi in (
        (
            "Optional foam tool roll",
            "clutter",
            (PREP_X - 1.14, 0.42, 1.153),
            (PREP_X - 0.78, 0.79, 1.193),
        ),
        (
            "Optional gauging block",
            "graphite",
            (PREP_X - 1.10, -0.55, 1.153),
            (PREP_X - 0.84, -0.37, 1.24),
        ),
        ("Optional grey tote", "clutter", (1.98, 0.80, 0.802), (2.58, 1.23, 1.03)),
        (
            "Optional spare rail stock",
            "steel",
            (-2.18, 1.14, 0.01),
            (-2.02, 1.44, 0.53),
        ),
    ):
        kit.box(name, material, lo, hi, bevel=0.012)
        result.append(name)
    rng = Random(193)
    for index in range(7):
        x, y = PREP_X - 1.04 + rng.uniform(-0.07, 0.14), 0.55 + rng.uniform(-0.10, 0.13)
        kit.tube("Optional steel washer", "steel", (x, y), 1.193, 1.2, 0.008, 0.017)
    result.append("Optional steel washer")
    return result


def stand(kit: Kit) -> None:
    for x_sign, y_sign in product((-1, 1), repeat=2):
        x, y = 1.16 * x_sign, 0.77 * y_sign
        name = "Teal" if x_sign < 0 else "Ochre"
        tag = f"{name} inspection upright" if y_sign < 0 else "Rear stand upright"
        tone = ("cyan" if x_sign < 0 else "ochre") if y_sign < 0 else "graphite"
        kit.box(tag, tone, (x - 0.047, y - 0.047, 0.034), (x + 0.047, y + 0.047, 2.055))
        kit.box(
            "Welded floor shoe",
            tone,
            (x - 0.083, y - 0.072, 0.004),
            (x + 0.083, y + 0.072, 0.044),
        )
        end = "l" if x_sign < 0 else "r"
        for z in (0.31, 0.94, 1.63, 1.98):
            kit.box(
                tag, tone, (x - 0.032, y - 0.056, z), (x + 0.032, y - 0.043, z + 0.024)
            )
        if y_sign < 0:
            for level, z in (("low", 1.11), ("high", 1.64), ("tip", 0.56)):
                stamp = f"{name} upright inlaid datum"
                kit.box(
                    stamp,
                    "paper",
                    (x - 0.022, y - 0.052, z - 0.012),
                    (x + 0.022, y - 0.047, z + 0.012),
                    bevel=0.002,
                )
                kit.mark(f"post_{end}_{level}", (x, y - 0.052, z), stamp)

    for x0, x1, y0, y1 in (
        (-1.23, -0.57, -0.83, 0.83),
        (0.57, 1.23, -0.83, 0.83),
        (-0.57, 0.57, -0.83, -0.57),
        (-0.57, 0.57, 0.57, 0.83),
    ):
        kit.box("Opaque centering collar", "graphite", (x0, y0, 1.96), (x1, y1, 2.04))
    kit.box(
        "Flat top datum apron", "graphite", (-1.12, -0.836, 1.87), (1.12, -0.793, 1.96)
    )
    for sign in (-1, 1):
        x = sign * 1.17
        tone, label, end = (
            ("cyan", "Teal", "l") if sign < 0 else ("ochre", "Ochre", "r")
        )
        tag = f"{label} dock rail"
        kit.box(tag, tone, (x - 0.054, -0.75, 2.000), (x + 0.054, 0.75, 2.048))
        kit.box(
            f"{label} lower frame gusset",
            tone,
            (x - 0.054, -0.73, 1.023),
            (x + 0.054, 0.73, 1.073),
        )
        for row, y in (("front", -0.55), ("back", 0.65)):
            kit.mark(f"dock_{end}_{row}", (x, y, 2.048), tag)

    kit.box("Pivot bearing beam", "steel", (-0.047, -0.72, 1.19), (0.047, 0.72, 1.334))
    kit.box(
        "Fixed rear bearing support",
        "graphite",
        (-0.049, 0.688, 0.173),
        (0.049, 0.753, 1.334),
    )
    for side in (-1, 1):
        y = side * 0.717
        kit.box(
            "Lower level frame rail",
            "trim",
            (-1.16, y - 0.023, 0.917),
            (1.16, y + 0.023, 0.990),
        )
    for side in (-1, 1):
        end = "l" if side < 0 else "r"
        kit.mark(f"level_{end}", (side * 1.1, -0.740, 0.99), "Lower level frame rail")
    kit.box(
        "Receiver chassis",
        "graphite",
        (-1.185, -0.74, 0.10),
        (1.185, 0.74, 0.174),
        bevel=0.012,
    )
    kit.box(
        "Receiver carrier plate",
        "trim",
        (-1.122, -0.63, 0.174),
        (1.122, 0.63, 0.196),
        bevel=0.007,
    )
    for y in (-0.63, 0.63):
        kit.box(
            "Receiver carrier index stop",
            "steel",
            (-1.05, y - 0.015, 0.178),
            (1.05, y + 0.015, 0.205),
        )

    for name, (x, y) in FRAME["tip_centers"].items():
        sign = 1 if x > 0 else -1
        x0, x1 = sorted((0.780 * sign, 1.107 * sign))
        y0, y1 = y - 0.295, y + 0.295
        top, neck = 1.203, 0.793
        corners = ((x0, y0), (x1, y0), (x1, y1), (x0, y1))
        center_x = (x0 + x1) / 2
        upper, throat = [], []
        for a, b in zip(corners, (*corners[1:], corners[0]), strict=True):
            for i in range(5):
                px, py = (a[0] + (b[0] - a[0]) * i / 5, a[1] + (b[1] - a[1]) * i / 5)
                unit = Vector((px - center_x, py - y)).normalized()
                upper.append((px, py, top))
                throat.append((x + 0.060 * unit[0], y + 0.060 * unit[1], neck))

        n = len(upper)
        funnel = f"Separate chute {name}"
        kit.mesh(
            funnel,
            "steel",
            upper + throat,
            [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)],
        )
        lip = 0.012
        for lo, hi in ((x0, x0 + lip), (x1 - lip, x1)):
            kit.box(funnel, "steel", (lo, y0, 1.170), (hi, y1, top), bevel=0.002)
        for lo, hi in ((y0, y0 + lip), (y1 - lip, y1)):
            kit.box(funnel, "steel", (x0, lo, 1.170), (x1, hi, top), bevel=0.002)
        tip = f"Open outlet {name}"
        kit.tube(tip, "steel", (x, y), 0.618, 0.794, 0.065, 0.088)
        kit.tube(tip, "ochre" if x > 0 else "cyan", (x, y), 0.607, 0.647, 0.064, 0.091)
        kit.mark(f"tip_{name}", (x, y, 0.607), tip)
        kit.mark(f"tip_rim_{name}", (x, y - 0.091, 0.635), tip)
        outer = x1 if x > 0 else x0
        kit.mark(f"mouth_{name}", (outer - sign * 0.007, y - 0.12, top), funnel)
        kit.mark(f"mouth_front_{name}", (outer - sign * 0.055, y0 + 0.005, top), funnel)
        kit.mark(f"mouth_inner_{name}", (outer - sign * 0.028, y - 0.16, 1.145), funnel)


def deck(kit: Kit, direction: int) -> None:
    length, width = FRAME["deck_end"], FRAME["deck_half_width"]

    def member(
        tag: str, material: str, y0: float, y1: float, z0: float, z1: float
    ) -> None:
        points = [
            (x, y, deck_z(x, direction) + z)
            for x, y, z in product((-length, length), (y0, y1), (z0, z1))
        ]
        kit.mesh(
            tag,
            material,
            points,
            [
                (0, 1, 3, 2),
                (4, 6, 7, 5),
                (0, 4, 5, 1),
                (2, 3, 7, 6),
                (0, 2, 6, 4),
                (1, 5, 7, 3),
            ],
        )

    member("Continuous planar guide deck", "steel", -width, width, -0.027, 0)
    for y in (-width + 0.009, 0, width - 0.009):
        member(
            "Continuous inclined guide wall",
            "cyan",
            y - 0.013,
            y + 0.013,
            0,
            FRAME["divider_height"],
        )
    for y in (-0.315, 0.315):
        member("Damped track", "mat", y - 0.250, y + 0.250, 0, 0.0015)
        for x in (-0.72, 0, 0.72):
            row = "far" if y > 0 else "near"
            kit.mark(
                f"track_{row}_{x}",
                (x, y, deck_z(x, direction) + 0.0015),
                "Damped track",
            )
    for sign in (-1, 1):
        x = sign * 0.802
        end = "l" if sign < 0 else "r"
        kit.mark(
            f"deck_{end}",
            (x, -width + 0.009, deck_z(x, direction) + FRAME["divider_height"]),
            "Continuous inclined guide wall",
        )
        kit.mark(
            f"deck_centre_{end}",
            (x, 0, deck_z(x, direction) + FRAME["divider_height"]),
            "Continuous inclined guide wall",
        )


def receivers(kit: Kit, yaw: int) -> None:
    for key, (x, y) in FRAME["tip_centers"].items():
        letter = GEOMETRY["base_cup_labels"][key]
        tag = f"Cup {letter} rim"
        for x0, x1, y0, y1 in (
            (x - 0.24, x - 0.21, y - 0.23, y + 0.24),
            (x + 0.21, x + 0.24, y - 0.23, y + 0.24),
            (x - 0.21, x + 0.21, y - 0.23, y - 0.18),
            (x - 0.21, x + 0.21, y + 0.18, y + 0.24),
        ):
            kit.box(tag, "cup", (x0, y0, 0.206), (x1, y1, 0.356), yaw=yaw, bevel=0.009)
        kit.box(
            f"Cup {letter} floor",
            "cup",
            (x - 0.21, y - 0.18, 0.185),
            (x + 0.21, y + 0.18, 0.214),
            yaw=yaw,
        )
        plaque = x + (0.165 if y > 0 else -0.165)
        kit.box(
            f"Cup {letter} label",
            "paper",
            (plaque - 0.072, y - 0.013, 0.334),
            (plaque + 0.072, y + 0.013, 0.462),
            yaw=yaw,
        )
        for face in (-1, 1):
            at = (plaque, y + face * 0.014, 0.401)
            kit.print_label(letter, at, face, yaw)
            world = turn(at, yaw)
            if world[1] < turn((x, y, 0), yaw)[1]:
                kit.mark(
                    f"label_{letter}", world, f"Cup {letter} ink", f"Cup {letter} label"
                )
        for sign in (-1, 1):
            key = "front" if ((sign > 0) == (yaw == 2)) else "back"
            local_y = y + sign * 0.202
            for side in (-1, 1):
                edge = "left" if ((side > 0) == (yaw == 2)) else "right"
                kit.mark(
                    f"cup_{letter}_{key}_{edge}",
                    turn((x + side * 0.184, local_y, 0.356), yaw),
                    tag,
                )
        kit.mark(
            f"cup_{letter}_center", turn((x, y, 0.214), yaw), f"Cup {letter} floor"
        )


def gravity(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    if layout != GEOMETRY:
        raise ValueError("The rendered stand must use the registered layout.")
    scene = g.scene()
    g.configure_render(
        scene,
        preset.width,
        preset.height,
        preset.threads,
        request.samples or preset.samples,
    )
    scene.world.use_nodes = True
    background = scene.world.node_tree.nodes["Background"]
    background.inputs["Color"].default_value = (0.78, 0.83, 0.86, 1)
    background.inputs["Strength"].default_value = 0.39
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.cycles.max_bounces = 2
    scene.cycles.diffuse_bounces = 1
    scene.cycles.use_denoising = request.stage != "prototype"

    detailed = request.stage != "prototype"
    kit = Kit(scene, detailed)
    props = workshop(kit, request.extra_clutter)
    prep_bench(kit)
    _, fixed_anchors = kit.group(lambda: stand(kit))
    area((-3.6, -0.85, 3.76), 2.9, 290)
    area((-0.18, -0.8, 4.42), 3.4, 390)
    fill = area((-0.4, -3.51, 2.26), 3.2, 200)
    fill.rotation_euler = (
        (Vector((0, 0, 1.09)) - fill.location).to_track_quat("-Z", "Y").to_euler()
    )

    groups: Record = {}
    for state_name, state in STATES.items():
        if state_name == "twin":
            continue
        for photograph in (1, 2):
            key = (
                "feeder",
                photograph,
                state["sleeve_u"],
                state["feeder_quarter_turns"] if photograph == 2 else 0,
            )
            if key not in groups:
                groups[key] = kit.group(lambda: feeder(kit, state, photograph == 1))
        direction = int(state["low_end_sign"])
        if ("deck", direction) not in groups:
            groups[("deck", direction)] = kit.group(lambda: deck(kit, direction))
        yaw = int(state["collector_quarter_turns"])
        if ("cups", yaw) not in groups:
            groups[("cups", yaw)] = kit.group(lambda: receivers(kit, yaw))

    def choose(capture: Capture) -> tuple[str, int]:
        return CONTROLS.get(capture.view.id, (capture.variant, capture.view.id))

    def active(
        capture: Capture,
    ) -> list[tuple[list[Obj], dict[str, tuple[Point, tuple[str, ...]]]]]:
        name, photograph = choose(capture)
        state = STATES[name]
        feeder_key = (
            ("feeder", 1, state["sleeve_u"], 0)
            if photograph == 1
            else ("feeder", 2, state["sleeve_u"], state["feeder_quarter_turns"])
        )
        return [
            groups[feeder_key],
            groups[("deck", int(state["low_end_sign"]))],
            groups[("cups", int(state["collector_quarter_turns"]))],
        ]

    def prepare(capture: Capture) -> Scene:
        chosen = {obj for items, _ in active(capture) for obj in items}
        for items, _ in groups.values():
            for item in items:
                visible = item in chosen
                item.hide_render = not visible
                item.hide_set(not visible)
        return scene

    def inspect(scene: Scene, camera: Obj, capture: Capture) -> Record:
        name, photograph = choose(capture)
        top, bottom = framing(photograph)
        width = preset.width
        height = round((bottom - top) * preset.width / PROFILE_WIDTH)
        scene.render.resolution_x, scene.render.resolution_y = width, height
        camera.data.sensor_fit = "HORIZONTAL"
        camera.data.shift_y = (PROFILE_HEIGHT / 2 - (top + bottom) / 2) / PROFILE_WIDTH
        bpy.context.view_layer.update()
        graph = bpy.context.evaluated_depsgraph_get()
        origin = camera.matrix_world.translation
        marks = fixed_anchors | {
            key: value
            for _, anchors in active(capture)
            for key, value in anchors.items()
        }
        seen = {}
        for key, (coords, tags) in marks.items():
            target = Vector(coords)
            image = world_to_camera_view(scene, camera, target)
            delta = target - origin
            hit, _, _, _, hit_obj, _ = scene.ray_cast(
                graph, origin, delta.normalized(), distance=delta.length + 0.04
            )
            in_view = image.z > 0 and 0 <= image.x <= 1 and 0 <= image.y <= 1
            feature = (hit_obj.get("feature") or hit_obj.name) if hit else None
            seen[key] = {
                "pixel": [round(image.x * width, 2), round((1 - image.y) * height, 2)],
                "in_frame": in_view,
                "visible": in_view and feature in tags,
                "first_hit": feature,
            }

        return {
            "state": name,
            "photograph": photograph,
            "native_size_px": [width, height],
            "sensor_shift_y": camera.data.shift_y,
            "projection_marks": seen,
            "route": disposition(STATES[name]),
            "continuous_lane": {
                "x_start_m": -FRAME["deck_end"],
                "x_stop_m": FRAME["deck_end"],
                "z_start_m": deck_z(
                    -FRAME["deck_end"], int(STATES[name]["low_end_sign"])
                ),
                "z_stop_m": deck_z(
                    FRAME["deck_end"], int(STATES[name]["low_end_sign"])
                ),
                "cross_slope": 0,
                "separate_chute_drop_m": 0.027,
            },
        }

    def finish(output: Path, captured: list[RenderedCapture]) -> Record:
        return {
            "authored_layout": layout,
            "answers": {
                name: disposition(state)["answer"] for name, state in STATES.items()
            },
            "background_props": props,
            "captures_inspected": [
                {
                    "variant": item.capture.variant,
                    "view": item.capture.view.id,
                    "sha256": item.sha256,
                    "findings": item.findings,
                }
                for item in captured
            ],
        }

    return CaptureSession(prepare, inspect, finish_pool=finish)
