"""Render simultaneous real transmitted and reflected light with an asymmetric handle stamp."""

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

WOOD = (0.43, 0.28, 0.16)
WALL = (0.34, 0.39, 0.36)
FELT = (TEAL, RUST, PURPLE, AMBER)
STAMP = (0.95, 0.83, 0.31)
SHELF = (0.31, 0.18, 0.07)
SIGNED_X = (0.12, -0.09, 0.12)


def optical_pane(s):
    mat = bpy.data.materials.new("Half-silvered two-way optical plate")
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    nodes.clear()
    glossy = nodes.new("ShaderNodeBsdfGlossy")
    glossy.inputs["Roughness"].default_value = 0
    mirror_tint = (0.88, 0.93, 1.0, 1.0)
    glossy.inputs["Color"].default_value = mirror_tint
    direct = nodes.new("ShaderNodeBsdfTransparent")
    direct.inputs["Color"].default_value = (0.83, 1, 0.89, 1)
    mix = nodes.new("ShaderNodeMixShader")
    mix.inputs[0].default_value = 0.48
    output = nodes.new("ShaderNodeOutputMaterial")
    links = mat.node_tree.links
    links.new(glossy.outputs[0], mix.inputs[1])
    links.new(direct.outputs[0], mix.inputs[2])
    links.new(mix.outputs[0], output.inputs["Surface"])
    mesh = bpy.data.meshes.new("Single optical face")
    mesh.from_pydata(
        [(5.0, -0.65, 0.11), (5.0, 4.85, 0.11), (5.0, 4.85, 3.67), (5.0, -0.65, 3.67)],
        [],
        [(0, 1, 2, 3)],
    )
    panel = bpy.data.objects.new("Half-silvered pane", mesh)
    s.scene.collection.objects.link(panel)
    panel.data.materials.append(mat)
    for y in (-0.70, 4.90):
        s.box(f"Metal mullion {y}", (5, y, 1.91), (0.125, 0.10, 3.84), CHARCOAL)
    for z in (0.09, 3.71):
        s.box(f"Pane rail {z}", (5, 2.1, z), (0.125, 5.65, 0.14), CHARCOAL)


def stamped_handle(s, x, y, z, direction):
    # A physical F composed of three metallic inserts on the optically correct front face.
    s.box("Blue handle body", (x, y, z), (0.14, 0.74, 0.58), BLUE, lit=True)
    s.box(
        "Upper metal socket collar",
        (x - direction * 0.095, y, z + 0.35),
        (0.13, 0.38, 0.11),
        CHARCOAL,
    )
    s.box(
        "Lower metal socket collar",
        (x - direction * 0.095, y, z - 0.35),
        (0.13, 0.38, 0.11),
        CHARCOAL,
    )
    face = x + direction * 0.076
    s.box(
        "Long stroke",
        (face, y - direction * 0.142, z),
        (0.012, 0.063, 0.34),
        STAMP,
        lit=True,
    )
    s.box(
        "Top crossbar",
        (face, y + direction * 0.015, z + 0.15),
        (0.013, 0.30, 0.057),
        STAMP,
        lit=True,
    )
    s.box(
        "Middle crossbar",
        (face, y - direction * 0.021, z + 0.042),
        (0.013, 0.222, 0.047),
        STAMP,
        lit=True,
    )


def shop(s):
    s.bench(-1, 10, -1, 8)
    s.box("Shop timber rear wall", (9.7, 3.3, 1.74), (0.14, 8.5, 3.46), WOOD)
    s.box("Side tiled planter wall", (4.7, 7.43, 1.72), (10.55, 0.13, 3.45), WALL)
    s.box("Side shelves", (7.3, 6.91, 1.10), (4.1, 0.56, 2.15), SHELF)
    for i, z in enumerate((0.53, 0.98, 1.44, 1.88)):
        s.box(f"Shelf {i}", (7.3, 6.56, z), (4.05, 0.60, 0.08), WOOD)
        for j in range(3):
            s.box(
                f"Supply bundle {i}-{j}",
                (5.83 + 1.16 * j, 6.51, z + 0.13),
                (0.48, 0.28, 0.23),
                (0.14 + j * 0.06, 0.16 + i * 0.05, 0.20),
            )
    if s.dressed:
        for i, (x, y) in enumerate(((0.3, 6.82), (8.8, 5.92), (2.1, 5.8))):
            s.box(f"Stock crate {i}", (x, y, 0.21), (0.61, 0.43, 0.41), WOOD)


def select_role(s: Studio, w: Record, role: int):
    if role == 1:
        shop(s)
        s.scene.cycles.max_bounces = 6
        s.scene.cycles.glossy_bounces = 4
        s.scene.cycles.transparent_max_bounces = 8
        optical_pane(s)
        if w["reflected"]:
            stamped_handle(s, 2.0, 3.0, 1.66, 1)
        else:
            stamped_handle(s, 8.0, 3.0, 1.66, -1)
        s.box(
            "Opaque side counter screens the near bracket",
            (1.2, 1.82, 1.35),
            (0.23, 0.80, 2.7),
            WOOD,
        )
        s.box(
            "Warm transmitted grip",
            (8.12, 4.12, 1.55),
            (0.10, 0.44, 0.46),
            (0.82, 0.26, 0.025),
            lit=True,
        )
        s.box(
            "Warm grip installation bracket",
            (8.20, 4.12, 1.55),
            (0.22, 0.78, 0.12),
            CHARCOAL,
        )
        camera = geometry.perspective((0, 0, 1.66), (8, 3.45, 1.66), 30)
        return camera, {
            "glyph": (7.924, 3.0, 1.66),
            "glyph_top": (7.924, 3.0, 1.83),
            "glyph_bottom": (7.924, 3.0, 1.49),
            "brass": (8.06, 4.12, 1.55),
        }
    if role == 2:
        s.bench(-2, 4, -3, 3)
        s.box("Work bench base", (1.47, 0, 0.68), (1.25, 2.0, 1.35), WOOD)
        s.box("Felt holding jig", (1.4, 0, 1.43), (0.86, 1.67, 0.15), WALL)
        stamped_handle(s, 1, 0, 1.55, -1)
        s.box("Sample cabinet back", (2.05, 0, 1.62), (0.16, 3.3, 3.2), WALL)
        return s.wall_camera(0.28, 0, 1.57, 2.10, "Sample orientation"), {
            "glyph": (0.924, 0, 1.55),
            "glyph_top": (0.924, 0, 1.72),
            "glyph_bottom": (0.924, 0, 1.38),
        }
    if role == 3:
        shop(s)
        marks = {}
        for x, name, color in ((2.0, "near", TEAL), (8.0, "far", RUST)):
            s.rod(f"{name} peg body", (x, 3, 0.087), 0.205, 0.11, WOOD)
            s.text("Mount", (x, 2.54, 0.035), 0.21)
            p = (x, 3, 0.15)
            s.rod(name, p, 0.102, 0.016, color, lit=True)
            marks[name] = p
        s.box("Optical wall threshold", (5, 2.10, 0.038), (0.050, 5.55, 0.07), CHARCOAL)
        s.text("Pane", (5, 0.42, 0.041), 0.19)
        for c, color, (x, y) in zip("ABCD", FELT, w["mats"], strict=True):
            x, y = x / 1000, y / 1000
            s.box(f"Floor mat {c}", (x, y, 0.047), (0.74, 0.63, 0.071), color)
            p = (x, y, 0.105)
            s.rod(c, p, 0.11, 0.015, color, lit=True)
            marks[c] = p
            s.text(c, (x, y + 0.21, 0.097), 0.15, BONE)
        for name, x, y, color, txt in (
            ("x0", 0.0, -0.45, BLUE, "0"),
            ("x1", 9.0, -0.45, AMBER, "9"),
            ("y0", -0.44, 0.0, BLUE, "0Y"),
            ("y1", -0.44, 7.0, AMBER, "7Y"),
        ):
            p = (x, y, 0.078)
            s.rod(name, p, 0.10, 0.024, color, lit=True)
            s.text(txt, (x + 0.24, y, 0.05), 0.19)
            marks[name] = p
        p = (5, -0.33, 0.091)
        s.rod("pane", p, 0.083, 0.02, PURPLE, lit=True)
        marks["pane"] = p
        return s.plan_camera(4.55, 3.02, 13.7, "Peg and mat survey"), marks
    s.bench(-1, 7, -3, 3)
    s.box("Service desk", (3, 0, 0.66), (2.45, 1.62, 1.25), WOOD)
    s.box(
        "Box containing the spare brass handle", (3, 0, 1.38), (1.37, 0.85, 0.25), WALL
    )
    s.box(
        "Unstamped spare brass handle",
        (3, 0.09, 1.59),
        (0.56, 0.22, 0.15),
        (0.63, 0.35, 0.048),
    )
    s.text("SERVICE STOCK", (3, -0.53, 1.31), 0.17, BONE)
    return s.direct_panel((1, -3, 4.5), (3, 0, 1.21), 4.65, "Closed fixture bay"), {}


def session(
    plan: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    answers = {k: answer(w) for k, w in plan["worlds"].items()}
    return begin(plan, request, preset, select_role, answers)
