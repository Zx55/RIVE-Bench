"""RGB captures of fitted optical hardware and a physically refracted pilot trace."""

from fractions import Fraction as Q
from math import sqrt

import bpy

from spatial_benchmark.blender import geometry
from spatial_benchmark.blender.optical_survey import (
    AMBER,
    BLUE,
    BONE,
    CHARCOAL,
    PURPLE,
    RUST,
    TEAL,
    Studio,
    begin,
)
from spatial_benchmark.dataset.authoring.spec import (
    CaptureSession,
    Record,
    RenderRequest,
)
from spatial_benchmark.dataset.case import RenderPreset

from .layout import answer

METAL = (0.19, 0.24, 0.25)
WOOD = (0.39, 0.24, 0.13)
GREEN = (0.09, 0.57, 0.18)
SOURCE_COLORS = (TEAL, RUST, PURPLE, AMBER)


def axis_mark(s, name, point, color, content, markers):
    s.rod(name, point, 0.11, 0.022, color, lit=True)
    x, y, z = point
    s.text(content, (x + 0.23, y + 0.16, z + 0.014), 0.19, CHARCOAL)
    markers[name] = point


def benches(s: Studio, x0, x1, y0, y1):
    s.bench(x0, x1, y0, y1)
    s.box(
        "Tool cabinet",
        ((x0 + x1) / 2, y1 - 0.35, 0.41),
        (x1 - x0 - 0.65, 0.53, 0.76),
        WOOD,
    )
    s.box(
        "Spare optic plates",
        ((x0 + x1) / 2, y1 - 0.35, 0.815),
        (x1 - x0 - 0.62, 0.57, 0.07),
        METAL,
    )
    for i in range(x0 + 1, x1):
        s.box(f"Drawer pull {i}", (i, y1 - 0.63, 0.47), (0.33, 0.048, 0.039), BONE)


def reference(s, marks, xs, ys, cross):
    for axis, endpoints in zip("xy", (xs, ys), strict=True):
        s.box(
            f"Survey ruler {axis}",
            (
                ((xs[0] + xs[1]) / 2, cross[1], 0.062)
                if axis == "x"
                else (cross[0], (ys[0] + ys[1]) / 2, 0.062)
            ),
            (
                (xs[1] - xs[0] + 0.17, 0.16, 0.038)
                if axis == "x"
                else (0.16, ys[1] - ys[0] + 0.17, 0.038)
            ),
            METAL,
        )
        for i, val in enumerate(endpoints):
            pt = (val, cross[1], 0.10) if axis == "x" else (cross[0], val, 0.10)
            axis_mark(s, axis + str(i), pt, (BLUE, AMBER)[i], str(val), marks)
        for val in range(endpoints[0] + 1, endpoints[1]):
            x, y = (val, cross[1]) if axis == "x" else (cross[0], val)
            dim = (0.025, 0.12, 0.016) if axis == "x" else (0.12, 0.025, 0.016)
            s.box(f"{axis} tick {val}", (x, y, 0.093), dim, BONE, lit=True)
            s.text(
                str(val),
                (x - 0.23 if axis == "y" else x, y - 0.24 if axis == "x" else y, 0.054),
                0.125,
            )


def glass(s: Studio, variant: Record, x0: float, x1: float) -> None:
    mat = bpy.data.materials.new("Parallel optical material")
    mat.use_nodes = True
    tree = mat.node_tree
    tree.nodes.clear()
    transparent = tree.nodes.new("ShaderNodeBsdfTransparent")
    transparent.inputs["Color"].default_value = (0.75, 0.90, 0.95, 1)
    refract = tree.nodes.new("ShaderNodeBsdfGlass")
    m, k = map(float, (Q(*variant["air"]), Q(*variant["inside"])))
    refract.inputs["IOR"].default_value = sqrt(
        (m * m / (1 + m * m)) / (k * k / (1 + k * k))
    )
    refract.inputs["Color"].default_value = (0.70, 0.85, 0.9, 1)
    refract.inputs["Roughness"].default_value = 0
    mix = tree.nodes.new("ShaderNodeMixShader")
    mix.inputs[0].default_value = 0.10
    end = tree.nodes.new("ShaderNodeOutputMaterial")
    tree.links.new(transparent.outputs[0], mix.inputs[1])
    tree.links.new(refract.outputs[0], mix.inputs[2])
    tree.links.new(mix.outputs[0], end.inputs["Surface"])
    geometry.block(
        "Homogeneous parallel optical cell",
        ((x0 + x1) / 2, 3.7, 0.64),
        (x1 - x0, 8.96, 1.25),
        mat,
    )
    for x in (x0, x1):
        for y in (-0.8, 8.2):
            s.box(f"Cell support {x} {y}", (x, y, 0.63), (0.12, 0.13, 1.26), METAL)
        s.box(
            f"Cell upper face frame {x}",
            (x, 3.1, 1.285),
            (0.044, 7.91, 0.047),
            (0.28, 0.37, 0.40),
        )


def pilot(s, world):
    benches(s, -3, 11, -3, 8)
    s.scene.cycles.max_bounces = 5
    s.scene.cycles.transparent_max_bounces = 8
    glass(s, world, 2, 6)
    m, k = Q(*world["air"]), Q(*world["inside"])
    exit_y = Q(3, 2) + 4 * k
    z = 1.12
    # The idealized fluorescent witness line uses exactly the same Snell direction as the pane medium.
    readings = [(-2, -1.5), (2, 1.5), (6, float(exit_y)), (10, float(exit_y + 4 * m))]
    marks = {}
    for i, ((x, y), (u, v)) in enumerate(zip(readings, readings[1:])):
        line = geometry.segment(
            (x, y), (u, v), z, 0.039, s.surface((0.81, 0.15, 0.06), True)
        )
        line.name = f"Snell pilot segment {i}"
    for i, ((x, y), color) in enumerate(
        zip(readings, (TEAL, RUST, PURPLE, TEAL), strict=True)
    ):
        p = (x, y, z + 0.025)
        axis_mark(s, f"pilot{i}", p, color, ("Start", "Entry", "Exit", "Air")[i], marks)
    reference(s, marks, (-2, 10), (-2, 7), (10.52, -2.31))
    s.text("PILOT LANE", (4.2, 0.68, 0.061), 0.30)
    return s.plan_camera(4.12, 2.01, 18.78, "Actual refracted pilot"), marks


def sockets(s, world):
    benches(s, -1, 4, -2, 6)
    marks = {}
    reference(s, marks, (0, 3), (-1, 5), (2.89, -1.38))
    s.box("Source patch rail", (0, 1.35, 0.15), (0.15, 4.55, 0.27), METAL)
    for key, y, color in zip("ABCD", world["sockets"], SOURCE_COLORS, strict=True):
        y = y / 1000
        s.box(f"Socket guide {key}", (0.07, y + 0.052, 0.28), (0.33, 0.12, 0.20), METAL)
        p = (0, y, 0.43)
        axis_mark(s, key, p, color, key, marks)
        rail = geometry.segment(
            (0, y), (0.51, y + 0.3825), 0.43, 0.049, s.surface(color, True)
        )
        rail.name = f"Parallel launch index {key}"
    return s.plan_camera(1.55, 1.95, 12.45, "Source socket row"), marks


def receiving(s, world):
    benches(s, 6, 14, 2, 12)
    marks = {}
    reference(s, marks, (7, 13), (3, 11), (13.1, 2.83))
    xa, xb = [x / 1000 for x in world["guard_depth"]]
    lo, hi = [x / 1000 for x in world["guard"]]
    s.box(
        "Opaque guard lower jamb",
        ((xa + xb) / 2, (2 + lo) / 2, 0.97),
        (xb - xa, lo - 2, 1.94),
        CHARCOAL,
    )
    s.box(
        "Opaque guard upper jamb",
        ((xa + xb) / 2, (hi + 11.8) / 2, 0.97),
        (xb - xa, 11.8 - hi, 1.94),
        CHARCOAL,
    )
    a, b = [x / 1000 for x in world["strip"]]
    s.box("Detector backplate", (12.05, 7.1, 0.8), (0.10, 9.4, 1.60), METAL)
    s.box("Green detector", (12.016, (a + b) / 2, 1.188), (0.032, b - a, 0.56), GREEN)
    s.text("GUARD", (7.64, 3.5, 0.041), 0.24)
    s.text("DETECTOR", (12.93, 5.3, 0.041), 0.24)
    for key, x, y, z, color, label in (
        ("near", xa, 3.6, 1.99, BLUE, "Near face"),
        ("far", xb, 10.05, 2.01, AMBER, "Far face"),
        ("lo", 8.0, lo, 1.962, TEAL, ""),
        ("hi", 8.0, hi, 1.962, RUST, ""),
        ("strip0", 12.0, a, 1.637, PURPLE, ""),
        ("strip1", 12.0, b, 1.637, TEAL, ""),
    ):
        axis_mark(s, key, (x, y, z), color, label, marks)
    s.box(
        "Green strip endpoint witness",
        (12.02, (a + b) / 2, 1.592),
        (0.04, b - a, 0.055),
        GREEN,
        lit=True,
    )
    return s.plan_camera(10.42, 6.87, 18.0, "Both guard edges and detector"), marks


def fixture(s, world, role):
    if role == 1:
        return pilot(s, world)
    if role == 2:
        return sockets(s, world)
    if role == 3:
        return receiving(s, world)
    benches(s, -1, 6, -2, 5)
    s.box("Spare cell packaging", (2.53, 1.14, 0.67), (3.36, 2.12, 1.29), WOOD)
    s.box("Unfitted clear face", (2.81, 1.14, 1.34), (2.62, 1.49, 0.08), METAL)
    s.text("EMPTY CARRIER", (2.51, 1.09, 1.40), 0.27, BONE)
    return s.direct_panel((1, -4.3, 4.9), (2.7, 1.3, 1.01), 6, "Stored empty cell"), {}


def session(
    plan: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    answers = {k: answer(w) for k, w in plan["worlds"].items()}
    return begin(plan, request, preset, fixture, answers)
