"""Signed carrier views with actual transparent glazing and attached tip tags."""

import bpy
from bpy.types import Object
from spatial_benchmark.blender.objects import area
from spatial_benchmark.dataset.authoring.spec import (
    CaptureSession,
    Record,
    RenderRequest,
)
from spatial_benchmark.dataset.case import RenderPreset
from spatial_benchmark.blender.optical_survey import (
    AMBER,
    BLUE,
    PURPLE,
    RUST,
    TEAL,
    P3,
    Studio,
    begin,
)
from .layout import K, answer


def point(x: float, y: float, z: float) -> P3:
    return x * K, y * K, z


def snap(
    studio: Studio, name: str, x: float, y: float, color: tuple[float, float, float]
) -> P3:
    pos = point(x, y, 0.055)
    studio.rod(name, pos, 0.11, 0.042, color, lit=True)
    return pos


def build(studio: Studio, w: Record, role: int) -> tuple[Object, dict[str, P3]]:
    marks = {}
    if role in (1, 4):
        studio.bench(-1, 7, -3, 4, K)
        marks["a"] = snap(studio, "Square-grid blue datum", 0, -2, BLUE)
        marks["b"] = snap(studio, "Square-grid brass datum", 6, 3, AMBER)
        if role == 1:
            for x, key, c in zip(
                w["depths"], ("near", "far"), (TEAL, RUST), strict=True
            ):
                studio.box(
                    "Brushed installation guide",
                    point(x, 0.5, 0.10),
                    (0.09, 4.8 * K, 0.19),
                    (0.25, 0.32, 0.34),
                )
                marks[key] = snap(studio, f"Visible {key} carrier key", x, -2, c)
        else:
            for y, k, c in zip(
                w["eyes"], "ABCD", (TEAL, RUST, PURPLE, AMBER), strict=True
            ):
                marks[k] = point(0, y, 0.05)
                studio.plan_label(k, marks[k], 0.135, c)
        return studio.plan_camera(
            2.8 * K, 0.3 * K, 9.9 * K, "Registered floor frame"
        ), marks

    key = "teal" if role == 2 else "rust" if role == 3 else "amber"
    color = {"teal": TEAL, "rust": RUST, "amber": AMBER}[key]
    side = 0 if role == 2 else 1
    endpoint = w["ends"][side] if role in (2, 3) else 0.8
    other = endpoint - 1.32 if side == 0 else endpoint + 1.18
    z = 1.64
    studio.bench(-1, 1, -4, 5, K)
    area((-2, 0, 4.8), 4, 560)
    glaze = studio.box(
        "Clear glazing",
        point(0.0, 0.25, 1.46),
        (0.04, 8.0 * K, 1.55),
        (0.75, 0.84, 0.86),
    )
    material = bpy.data.materials.new("Clear plate transmission")
    material.use_nodes = True
    tree = material.node_tree
    bsdf = tree.nodes.get("Principled BSDF")
    bsdf.inputs["Transmission Weight"].default_value = 0.96
    bsdf.inputs["Roughness"].default_value = 0.1
    bsdf.inputs["Base Color"].default_value = (0.91, 0.94, 0.98, 1)
    glaze.data.materials[0] = material
    for y in (-3.7, 4.2):
        studio.box("Panel frame support", point(0, y, 1.46), (0.11, 0.09, 1.72), color)
    studio.box(
        "Yellow stripe",
        point(-0.045, (endpoint + other) / 2, z),
        (0.02, abs(endpoint - other) * K, 0.057),
        AMBER,
        lit=True,
    )
    marks["a"] = point(-0.06, -3, 0.87)
    marks["b"] = point(-0.06, 4, 0.87)
    marks["end"] = point(-0.06, endpoint, z)
    for name, where, c in (
        ("a", marks["a"], BLUE),
        ("b", marks["b"], AMBER),
        ("end", marks["end"], RUST),
    ):
        studio.rod(name, where, 0.095, 0.03, c, wall=True, lit=True)
    studio.rod(
        "Matching basal mounting key",
        point(-0.05, -3.45, 0.86),
        0.11,
        0.04,
        color,
        wall=True,
        lit=True,
    )
    return studio.wall_camera(
        0, 0.35 * K, 1.45, 6.35, f"Transparent panel {role}"
    ), marks


def session(
    plan: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    return begin(
        plan,
        request,
        preset,
        build,
        {v: answer(plan["worlds"][v]) for v in ("base", "twin")},
    )
