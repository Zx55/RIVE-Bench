"""Render the candidate library bay from the shared metric layout."""

from argparse import ArgumentParser
from pathlib import Path
from random import Random

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

from spatial_benchmark.blender.geometry import (
    block,
    configure_render,
    perspective,
    render,
    scene,
)
from spatial_benchmark.dataset.authoring.spec import (
    Capture,
    CaptureSession,
    Record,
    RenderedCapture,
    RenderRequest,
)
from spatial_benchmark.dataset.case import RenderPreset

from .layout import (
    CAMERAS,
    DEPTH,
    ITEMS,
    LID_BOTTOM,
    LID_TOP,
    RUNNER_HEIGHT,
    RUNNER_X,
    SEAM_BACK,
    SEAM_FRONT,
    SEAM_HALF_GAP,
    WIDTH,
    Footprint,
    OPTION_ITEMS,
    OPTIONS,
)


Color = tuple[float, float, float]
Point = tuple[float, float, float]


def material(name: str, color: Color, roughness: float = 0.67) -> bpy.types.Material:
    surface = bpy.data.materials.new(name)
    surface.diffuse_color = (*color, 1)
    surface.use_nodes = True
    shader = surface.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = (*color, 1)
    shader.inputs["Roughness"].default_value = roughness
    return surface


def textured_material(
    name: str,
    color: Color,
    light: Color,
    scale: Point,
    strength: float,
) -> bpy.types.Material:
    surface = material(name, color)
    tree = surface.node_tree
    shader = tree.nodes.get("Principled BSDF")
    coordinates = tree.nodes.new("ShaderNodeTexCoord")
    mapping = tree.nodes.new("ShaderNodeVectorMath")
    mapping.operation = "MULTIPLY"
    mapping.inputs[1].default_value = scale
    noise = tree.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 4.0
    noise.inputs["Detail"].default_value = 2.0
    tones = tree.nodes.new("ShaderNodeValToRGB")
    tones.color_ramp.elements[0].position = 0.17
    tones.color_ramp.elements[0].color = (*color, 1)
    tones.color_ramp.elements[1].position = 0.83
    tones.color_ramp.elements[1].color = (*light, 1)
    bump = tree.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = strength
    bump.inputs["Distance"].default_value = 0.012

    tree.links.new(coordinates.outputs["Object"], mapping.inputs[0])
    tree.links.new(mapping.outputs[0], noise.inputs["Vector"])
    tree.links.new(noise.outputs["Fac"], tones.inputs[0])
    tree.links.new(tones.outputs[0], shader.inputs["Base Color"])
    tree.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    tree.links.new(bump.outputs[0], shader.inputs["Normal"])
    return surface


def bevel(obj: bpy.types.Object, edge: float) -> bpy.types.Object:
    modifier = obj.modifiers.new("Softened edges", "BEVEL")
    modifier.width = edge
    modifier.segments = 3
    normals = obj.modifiers.new("Weighted normals", "WEIGHTED_NORMAL")
    normals.keep_sharp = True
    return obj


def box(
    name: str,
    center: Point,
    size: Point,
    surface: bpy.types.Material,
    edge: float = 0.002,
) -> bpy.types.Object:
    obj = block(name, center, size, surface)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return bevel(obj, edge)


def polygon_slab(
    name: str,
    contour: tuple[tuple[float, float], ...],
    low: float,
    high: float,
    surface: bpy.types.Material,
) -> bpy.types.Object:
    count = len(contour)
    vertices = [(x, y, z) for z in (low, high) for x, y in contour]
    faces = [tuple(reversed(range(count))), tuple(range(count, 2 * count))]
    for index in range(count):
        following = (index + 1) % count
        faces.append((index, following, following + count, index + count))

    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(surface)
    return bevel(obj, 0.002)


def area_light(
    name: str, center: Point, target: Point, energy: float, size: float
) -> None:
    bpy.ops.object.light_add(type="AREA", location=center)
    light = bpy.context.object
    light.name = name
    light.data.energy = energy
    light.data.shape = "DISK"
    light.data.size = size
    light.rotation_euler = (
        (Vector(target) - light.location).to_track_quat("-Z", "Y").to_euler()
    )


def build_seat(seam: tuple[int, int]) -> bpy.types.Object:
    oak = textured_material(
        "Seat oak", (0.29, 0.142, 0.061), (0.54, 0.32, 0.15), (2, 48, 38), 0.10
    )
    rim = material("Oak frame", (0.34, 0.174, 0.086))
    panel = textured_material(
        "Inset woodwork", (0.25, 0.103, 0.04), (0.40, 0.206, 0.096), (22, 20, 2), 0.10
    )
    dark = material("Recess behind lid", (0.031, 0.015, 0.008))
    cloth = textured_material(
        "Woven linen runner",
        (0.33, 0.29, 0.23),
        (0.51, 0.46, 0.37),
        (90, 100, 100),
        0.17,
    )
    border = material("Runner binding", (0.19, 0.15, 0.12))

    box("Storage seat plinth", (1.25, 0.45, 0.061), (2.43, 0.78, 0.122), dark, 0.006)
    box("Storage seat frame", (1.25, 0.45, 0.272), (2.46, 0.849, 0.42), rim, 0.006)
    box("Continuous upper rim", (1.25, 0.45, 0.471), (2.50, 0.90, 0.042), rim, 0.003)
    box("Cavity beneath the lid seam", (1.25, 0.45, 0.501), (2.47, 0.87, 0.018), dark)

    for face_y in (0.013, 0.887):
        for left, right in ((0.06, 0.76), (0.785, 1.80), (1.827, 1.989), (2.013, 2.43)):
            box(
                "Inset cabinet face",
                ((left + right) / 2.0, face_y, 0.257),
                (right - left, 0.030, 0.302),
                panel,
                0.007,
            )

    depth = DEPTH / 1000
    width = WIDTH / 1000
    front, back = (value / 1000 for value in seam)
    gap = SEAM_HALF_GAP / 1000
    polygon_slab(
        "Lid at bookcase end",
        ((0.0, 0.0), (front - gap, 0.0), (back - gap, depth), (0.0, depth)),
        LID_BOTTOM / 1000,
        LID_TOP / 1000,
        oak,
    )
    polygon_slab(
        "Lid at window end",
        (
            (front + gap, 0.0),
            (width - 0.06, 0.0),
            (width, 0.06),
            (width, depth - 0.06),
            (width - 0.06, depth),
            (back + gap, depth),
        ),
        LID_BOTTOM / 1000,
        LID_TOP / 1000,
        oak,
    )

    lid_z = (LID_TOP + LID_BOTTOM) / 2000
    lid_height = (LID_TOP - LID_BOTTOM) / 1000
    for y, x in ((-0.002, front), (depth + 0.002, back)):
        box(
            "Dark seam end backing",
            (x, y, lid_z),
            (2 * gap, 0.004, lid_height - 0.003),
            dark,
            0.0005,
        )

    runner_x0, runner_x1 = (value / 1000 for value in RUNNER_X)
    runner_h = RUNNER_HEIGHT / 1000
    runner_z = LID_TOP / 1000 + runner_h / 2
    runner = bpy.data.objects.new("Runner assembly", None)
    bpy.context.collection.objects.link(runner)
    box(
        "Linen across the joint",
        ((runner_x0 + runner_x1) / 2, depth / 2, runner_z),
        (runner_x1 - runner_x0, depth + 0.004, runner_h),
        cloth,
    ).parent = runner
    for x in (runner_x0 + 0.018, runner_x1 - 0.018):
        box(
            "Runner edge stitch",
            (x, depth / 2, runner_z + 0.004),
            (0.006, depth, 0.002),
            border,
        ).parent = runner
    return runner


def footprint_geometry(footprint: Footprint) -> tuple[float, float, float, float]:
    x0, x1 = (value / 1000 for value in footprint.x)
    y0, y1 = (value / 1000 for value in footprint.y)
    return (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0


def build_items() -> None:
    navy = material("Blue enamel", (0.019, 0.111, 0.29), 0.33)
    ivory = material("Warm ivory", (0.80, 0.70, 0.50))
    wicker = textured_material(
        "Woven honey rattan",
        (0.27, 0.118, 0.037),
        (0.58, 0.34, 0.12),
        (65, 60, 40),
        0.22,
    )
    paper = material("Book paper", (0.78, 0.70, 0.53))
    scarlet = material("Rust red cover", (0.46, 0.021, 0.024))
    green = material("Green cover", (0.098, 0.20, 0.067))
    black = material("Black bookmark", (0.041, 0.036, 0.026))
    z = (LID_TOP + RUNNER_HEIGHT) / 1000

    for footprint, cover, thickness in (
        (ITEMS[2], scarlet, 0.038),
        (ITEMS[3], green, 0.028),
    ):
        x, y, width, depth = footprint_geometry(footprint)
        box(
            footprint.name + " lower cover",
            (x, y, z + 0.003),
            (width, depth, 0.006),
            cover,
        )
        box(
            footprint.name + " pages",
            (x, y, z + thickness / 2),
            (width - 0.009, depth - 0.010, thickness - 0.009),
            paper,
        )
        box(
            footprint.name + " top cover",
            (x, y, z + thickness - 0.003),
            (width, depth, 0.006),
            cover,
        )
        box(
            footprint.name + " binding",
            (x - width / 2 + 0.005, y, z + thickness / 2),
            (0.010, depth, thickness),
            cover,
            0.004,
        )
        if footprint == ITEMS[3]:
            box(
                "Notebook elastic",
                (x + width * 0.32, y, z + thickness),
                (0.010, depth + 0.002, 0.003),
                black,
            )

    x, y, width, depth = footprint_geometry(ITEMS[0])
    box("Blue tea tin", (x, y, z + 0.057), (width, depth, 0.114), navy, 0.012)
    box("Tea tin lid rim", (x, y, z + 0.114), (width, depth, 0.018), navy, 0.008)
    for offset in (-0.055, 0.0, 0.055):
        box(
            "Ivory tin stripe",
            (x + offset, y, z + 0.123),
            (0.008, depth * 0.92, 0.0015),
            ivory,
            0.001,
        )
        box(
            "Ivory tin edge stripe",
            (x + offset, y - depth / 2, z + 0.056),
            (0.008, 0.0015, 0.095),
            ivory,
            0.001,
        )

    x, y, width, depth = footprint_geometry(ITEMS[1])
    box("Wicker tray base", (x, y, z + 0.011), (width, depth, 0.022), wicker, 0.009)
    for edge_x in (x - width / 2 + 0.009, x + width / 2 - 0.009):
        box(
            "Wicker tray short rim",
            (edge_x, y, z + 0.033),
            (0.018, depth, 0.047),
            wicker,
            0.008,
        )
    for edge_y in (y - depth / 2 + 0.009, y + depth / 2 - 0.009):
        box(
            "Wicker tray long rim",
            (x, edge_y, z + 0.033),
            (width, 0.018, 0.047),
            wicker,
            0.008,
        )


def build_room(dressed: bool) -> None:
    paint = material("Limestone wall", (0.67, 0.65, 0.57))
    floor = textured_material(
        "Oiled floorboards",
        (0.26, 0.13, 0.066),
        (0.44, 0.26, 0.13),
        (47, 1.2, 38),
        0.07,
    )
    trim = material("Window frames", (0.83, 0.77, 0.67))
    glass = material("Reflective sky pane", (0.43, 0.59, 0.64), 0.28)
    putty = material("Painted bookcase", (0.22, 0.26, 0.20))
    dark = material("Shelf backing", (0.109, 0.12, 0.091))

    box("Reading room floor", (1.18, 0.2, -0.055), (9, 10, 0.10), floor)
    box("Bay wall", (1.18, 3.53, 1.65), (9, 0.10, 3.30), paint)
    box("Aisle wall", (1.18, -3.32, 1.65), (9, 0.10, 3.30), paint)
    box("Bookcase-side wall", (-3.48, 0.20, 1.65), (0.10, 7, 3.30), paint)
    box("Garden-side wall", (4.87, 0.2, 1.65), (0.10, 8, 3.30), paint)
    box("Side wall skirting", (4.807, 0.2, 0.080), (0.026, 8, 0.150), trim)
    box("Window bay skirting", (1.18, 3.466, 0.080), (9, 0.026, 0.150), trim)
    box("Aisle skirting", (1.18, -3.255, 0.080), (9, 0.026, 0.150), trim)

    box("Bay sash frame", (1.35, 3.46, 1.55), (2.50, 0.09, 1.55), trim)
    box("Bay sash glass", (1.35, 3.407, 1.55), (2.33, 0.025, 1.40), glass)
    box("Bay side sill", (1.35, 3.34, 0.77), (2.54, 0.30, 0.058), trim)
    for x in (0.95, 1.75):
        box("Bay mullion", (x, 3.384, 1.55), (0.037, 0.040, 1.42), trim)
    box("Bay cross rail", (1.35, 3.384, 1.42), (2.37, 0.040, 0.035), trim)

    for y in (-0.34, 1.38):
        box("Window casing", (4.797, y, 1.74), (0.09, 1.66, 2.23), trim)
        box("Window panes", (4.740, y, 1.74), (0.025, 1.45, 2.03), glass)
        box("Wide sill", (4.689, y, 0.69), (0.30, 1.70, 0.056), trim)
        box("Window mullion", (4.72, y, 1.74), (0.045, 0.035, 2.06), trim)
        box("Window transom", (4.72, y, 1.94), (0.045, 1.49, 0.030), trim)

    box("Bookcase back", (-0.60, 0.79, 1.02), (0.79, 0.034, 1.98), dark)
    for x in (-1.01, -0.19):
        box("Bookcase stile", (x, 0.545, 1.02), (0.064, 0.52, 1.98), putty)
    for z in (0.09, 0.465, 0.865, 1.265, 1.665, 2.02):
        box("Bookcase shelf", (-0.60, 0.554, z), (0.764, 0.503, 0.044), putty)

    if dressed:
        add_clutter(putty, floor)


def add_clutter(putty: bpy.types.Material, oak: bpy.types.Material) -> None:
    random = Random(73)
    colors = (
        (0.28, 0.065, 0.035),
        (0.11, 0.19, 0.23),
        (0.61, 0.40, 0.14),
        (0.28, 0.25, 0.16),
        (0.20, 0.25, 0.13),
    )
    jackets = [
        material(f"Shelf book jacket {index}", color)
        for index, color in enumerate(colors)
    ]
    paper = material("Paperback page edges", (0.71, 0.64, 0.47))
    for shelf_z in (0.11, 0.487, 0.887, 1.287, 1.687):
        x = random.uniform(-0.96, -0.83)
        while x < -0.26:
            height = random.uniform(0.15, 0.31)
            width = random.uniform(0.018, 0.046)
            depth = random.uniform(0.11, 0.25)
            y = random.uniform(0.49, 0.57)
            box(
                "Paperback",
                (x, y, shelf_z + height / 2),
                (width, depth, height),
                random.choice(jackets),
            )
            box(
                "Paperback pages",
                (x, y + 0.008, shelf_z + height),
                (width * 0.8, depth * 0.91, 0.002),
                paper,
            )
            x += width + random.choice((0.003, 0.004, 0.007, 0.024, 0.077))

    box("Nearby study table", (3.46, 1.97, 0.731), (0.97, 0.66, 0.045), oak, 0.013)
    for x in (3.05, 3.87):
        for y in (1.71, 2.23):
            box("Study table leg", (x, y, 0.36), (0.048, 0.048, 0.72), oak, 0.005)
    for x, y, z, angle in ((3.29, 1.92, 0.755, 0.16), (3.33, 1.87, 0.759, -0.19)):
        box(
            "Reading notes", (x, y, z), (0.19, 0.24, 0.003), paper
        ).rotation_euler.z = angle

    box("Desk lamp base", (3.72, 2.13, 0.78), (0.19, 0.19, 0.045), putty, 0.017)
    box("Desk lamp stem", (3.72, 2.13, 0.94), (0.025, 0.025, 0.29), putty)
    bpy.ops.mesh.primitive_cone_add(
        vertices=48,
        radius1=0.124,
        radius2=0.080,
        depth=0.141,
        location=(3.72, 2.13, 1.10),
    )
    bpy.context.object.data.materials.append(paper)

    mat = textured_material(
        "Aisle rug", (0.17, 0.17, 0.135), (0.29, 0.28, 0.22), (105, 105, 65), 0.12
    )
    box("Aisle rug field", (1.01, -2.18, 0.006), (2.61, 1.39, 0.013), mat, 0.005)
    for x in (-0.18, 2.20):
        box("Woven rug stripe", (x, -2.18, 0.013), (0.027, 1.35, 0.001), putty, 0.001)

    pots = material("Unglazed red clay", (0.38, 0.18, 0.11))
    leaf = material("Window plant leaves", (0.085, 0.22, 0.051), 0.48)
    soil = material("Potting earth", (0.068, 0.040, 0.025))
    bpy.ops.mesh.primitive_cone_add(
        vertices=40,
        radius1=0.08,
        radius2=0.12,
        depth=0.19,
        location=(2.36, 3.31, 0.904),
    )
    bpy.context.object.data.materials.append(pots)
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=40, radius=0.108, depth=0.012, location=(2.36, 3.31, 0.997)
    )
    bpy.context.object.data.materials.append(soil)
    for index in range(17):
        base = Vector(
            (
                2.36 + random.uniform(-0.06, 0.06),
                3.30 + random.uniform(-0.05, 0.05),
                0.99,
            )
        )
        tip = base + Vector(
            (
                random.uniform(-0.16, 0.16),
                random.uniform(-0.15, 0.15),
                random.uniform(0.09, 0.31),
            )
        )
        bpy.ops.mesh.primitive_uv_sphere_add(
            segments=12, ring_count=8, location=(base + tip) / 2
        )
        obj = bpy.context.object
        obj.name = f"Window plant leaf {index + 1}"
        obj.scale = (0.014, 0.0045, (tip - base).length / 2)
        obj.rotation_euler = (tip - base).to_track_quat("Z", "Y").to_euler()
        obj.data.materials.append(leaf)
        for polygon in obj.data.polygons:
            polygon.use_smooth = True

    picture = material("Print vellum", (0.59, 0.54, 0.44))
    print_blue = material("Slate print ink", (0.13, 0.20, 0.24))
    box("Framed print", (1.29, -3.258, 1.25), (0.54, 0.037, 0.43), putty, 0.006)
    box("Framed paper inset", (1.29, -3.238, 1.25), (0.48, 0.005, 0.37), picture)
    for x, z, angle in ((1.27, 1.24, 0.24), (1.35, 1.28, -0.12), (1.44, 1.18, 0.34)):
        box(
            "Woodcut texture", (x, -3.234, z), (0.079, 0.004, 0.10), print_blue
        ).rotation_euler.y = angle


def build_frame(
    preset: RenderPreset,
    seam: tuple[int, int],
) -> tuple[bpy.types.Scene, bpy.types.Object]:
    state = scene()
    configure_render(state, preset.width, preset.height, preset.threads, preset.samples)
    state.world.use_nodes = True
    background = state.world.node_tree.nodes.get("Background")
    background.inputs[0].default_value = (0.39, 0.44, 0.52, 1.0)
    background.inputs[1].default_value = 0.21

    build_room(preset.background_clutter)
    runner = build_seat(seam)
    build_items()
    area_light("Bay daylight", (4.16, 1.18, 2.36), (0.55, 0.33, 0.54), 330, 2.5)
    area_light("Ceiling bounce", (0.9, -0.45, 3.06), (1.2, 0.38, 0.28), 155, 2.6)
    area_light("Aisle fill", (-1.25, -1.36, 1.86), (1.3, 0.31, 0.39), 78, 2.2)
    return state, runner


def projected_markers(
    state: bpy.types.Scene,
    camera: bpy.types.Object,
    seam: tuple[int, int],
    name: str,
) -> Record:
    def mark(x: int, y: int, z: int) -> list[float]:
        vector = Vector((x / 1000, y / 1000, z / 1000))
        u, v, _ = world_to_camera_view(state, camera, vector)
        return [
            round(u * state.render.resolution_x, 3),
            round((1 - v) * state.render.resolution_y, 3),
        ]

    runner_z = LID_TOP + RUNNER_HEIGHT
    corners = (
        (RUNNER_X[0], 0),
        (RUNNER_X[1], 0),
        (RUNNER_X[1], DEPTH),
        (RUNNER_X[0], DEPTH),
    )
    marks = {"runner_corners": [mark(x, y, runner_z) for x, y in corners]}
    if name == "front":
        marks["notch"] = mark(seam[0], -3, LID_TOP - 4)
    if name == "rear":
        marks["notch"] = mark(seam[1], DEPTH + 3, LID_TOP - 4)

    marks["footprint_corners"] = {
        letter: [mark(x, y, runner_z) for x in item.x for y in item.y]
        for letter, item in zip(OPTIONS, OPTION_ITEMS, strict=True)
    }
    return marks


def evaluated_geometry(state: bpy.types.Scene) -> Record:
    left = state.objects["Lid at bookcase end"]
    right = state.objects["Lid at window end"]
    bounds = {
        name: [
            [round(axis * 1000) for axis in obj.matrix_world @ vertex.co]
            for vertex in obj.data.vertices[: len(obj.data.vertices) // 2]
        ]
        for name, obj in (("left_lid_mm", left), ("right_lid_mm", right))
    }
    item_names = (
        "Wicker tray base",
        "Red book lower cover",
        "Green notebook lower cover",
        "Blue tea tin",
    )
    bounds["items_mm"] = {}
    for letter, name in zip(OPTIONS, item_names, strict=True):
        obj = state.objects[name]
        corners = [obj.matrix_world @ Vector(point) for point in obj.bound_box]
        bounds["items_mm"][letter] = {
            key: [
                round(fn(corner[axis] for corner in corners) * 1000)
                for fn in (min, max)
            ]
            for axis, key in enumerate(("x", "y"))
        }
    return bounds


def session(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    active = None
    state = None
    runner = None
    bounds = {}

    def prepare(capture: Capture) -> bpy.types.Scene:
        nonlocal active, state, runner
        if active != capture.variant:
            active = capture.variant
            seam = tuple(layout[active]["seam_mm"])
            state, runner = build_frame(preset, seam)
            bpy.context.view_layer.update()
            bounds[active] = evaluated_geometry(state)

        for child in runner.children:
            child.hide_render = capture.private
        return state

    def inspect(
        state: bpy.types.Scene,
        camera: bpy.types.Object,
        capture: Capture,
    ) -> Record:
        seam = tuple(layout[capture.variant]["seam_mm"])
        return projected_markers(state, camera, seam, capture.view.name)

    def finish(output: Path, captures: list[RenderedCapture]) -> Record:
        return {
            "authored_layout": layout,
            "evaluated_geometry": bounds,
            "captures": [
                {
                    "variant": item.capture.variant,
                    "view": item.capture.view.id,
                    "path": item.capture.relative_path.as_posix(),
                    "sha256": item.sha256,
                    "private": item.capture.private,
                    "findings": item.findings,
                }
                for item in captures
            ],
        }

    return CaptureSession(prepare, inspect, finish_pool=finish)


def main() -> None:
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--dressed", action="store_true")
    parser.add_argument(
        "--views", nargs="+", choices=tuple(CAMERAS), default=list(CAMERAS)
    )
    parser.add_argument("--threads", type=int, default=4)
    parser.add_argument("--seam", nargs=2, type=int, default=(SEAM_FRONT, SEAM_BACK))
    args = parser.parse_args()

    preset = (
        RenderPreset(1056, 736, 18, args.threads, True)
        if args.dressed
        else RenderPreset(740, 510, 5, args.threads)
    )
    state, runner = build_frame(preset, tuple(args.seam))

    for name in args.views:
        location, look, lens = CAMERAS[name]
        for child in runner.children:
            child.hide_render = name == "oracle"
        camera = perspective(location, look, lens)
        render(state, camera, args.output / f"{name}.png")


if __name__ == "__main__":
    main()
