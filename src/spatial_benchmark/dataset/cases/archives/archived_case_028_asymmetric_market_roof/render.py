"""Render the market-shelter prototype with CPU Cycles."""

from argparse import ArgumentParser
from pathlib import Path

import bpy
from mathutils import Vector

from spatial_benchmark.blender.geometry import (
    configure_render,
    material,
    perspective,
    render,
    scene,
)
from spatial_benchmark.blender.objects import area, cube, cylinder
from spatial_benchmark.dataset.authoring.spec import (
    Capture,
    CaptureSession,
    Record,
    RenderedCapture,
    RenderRequest,
)
from spatial_benchmark.dataset.case import RenderPreset

from .layout import (
    CAPTURE_WORLDS,
    EXTERIOR_CENTERS,
    ROOF_BACK,
    SPAN,
    STATES,
    VIEWS,
    Plane,
    Rack,
    layout,
    ridge,
)


Color = tuple[float, float, float]
Point = tuple[float, float, float]
PALETTES = {
    "Burgundy": (0.37, 0.043, 0.070),
    "Amber": (0.64, 0.30, 0.024),
    "Blue": (0.052, 0.216, 0.44),
    "Green": (0.118, 0.28, 0.087),
}
RESOLUTIONS = {
    "roof_section": (1050, 660),
    "rack_heights": (1050, 600),
    "floor_plan": (1050, 660),
    "facade": (1050, 525),
    "oracle": (1050, 590),
}


def diffuse(name: str, color: Color) -> bpy.types.Material:
    return material(name, color, shader="diffuse")


def board(
    name: str,
    contour: list[tuple[float, float]],
    front: float,
    back: float,
    paint: bpy.types.Material,
) -> None:
    count = len(contour)
    points = [(x, y, z) for y in (front, back) for x, z in contour]
    faces = [tuple(range(count)), tuple(reversed(range(count, count * 2)))]
    for index in range(count):
        next_index = (index + 1) % count
        faces.append((index, index + count, next_index + count, next_index))
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(points, [], faces)
    mesh.update()
    profile = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(profile)
    profile.data.materials.append(paint)


def roof(left: Plane, right: Plane) -> None:
    wood = diffuse("Pale weathered roof underside", (0.55, 0.42, 0.26))
    siding = diffuse("Shelter painted rails", (0.27, 0.33, 0.29))
    rail_trim = diffuse("Light knee-rail inlay", (0.69, 0.68, 0.58))
    x = ridge(left, right)
    for name, plane, low, high in (
        ("Left slope", left, 0, x),
        ("Right slope", right, x, SPAN),
    ):
        contour = [
            (low, plane.at(low)),
            (high, plane.at(high)),
            (high, plane.at(high) + 0.048),
            (low, plane.at(low) + 0.048),
        ]
        board(name, contour, 0.04, ROOF_BACK, wood)

    pale = diffuse("Pale west eave frame", (0.70, 0.74, 0.67))
    dark = diffuse("Charcoal east eave frame", (0.10, 0.13, 0.13))
    for position, plane, finish, index, offsets in (
        (0.045, left, pale, dark, (0.0,)),
        (4.755, right, dark, pale, (-0.075, 0.075)),
    ):
        high = plane.at(position)
        for y in (0.14, ROOF_BACK - 0.09):
            cube(
                "Continuous eave upright",
                (position, y, high / 2),
                (0.090, 0.104, high),
                finish,
                0.003,
            )
            for offset in offsets:
                cube(
                    "Eave post index stripe",
                    (position, y - 0.053, 0.58 + offset),
                    (0.087, 0.002, 0.060),
                    index,
                    0.001,
                )
        cube(
            "Matched eave paving border",
            (position, 0.80, 0.008),
            (0.093, 5.2, 0.012),
            finish,
            0.002,
        )
        for offset in offsets:
            cube(
                "Eave paving index stripe",
                (position, 1.40 + offset, 0.0145),
                (0.087, 0.060, 0.001),
                index,
                0,
            )

    cube("Fixed knee rail", (2.4, 0.27, 0.82), (4.80, 0.066, 0.084), siding, 0.004)
    cube("Knee-rail inlay", (2.4, 0.236, 0.836), (4.79, 0.002, 0.020), rail_trim, 0)
    for x, finish in ((1.095, pale), (3.250, dark)):
        cube(
            "Indexed knee-rail upright",
            (x, 0.267, 0.41),
            (0.052, 0.061, 0.82),
            finish,
            0.003,
        )
    cube(
        "Low paving curb under the rail",
        (2.4, 0.28, 0.032),
        (4.84, 0.077, 0.064),
        siding,
        0.002,
    )


def frontage() -> None:
    teal = diffuse("Decorative painted false front", (0.16, 0.31, 0.28))
    chalk = diffuse("Pale market frontage trim", (0.64, 0.55, 0.39))
    brown = diffuse("Stone frontage foundation", (0.26, 0.23, 0.18))
    profile = [(-0.10, 1.52), (4.90, 1.52), (4.90, 2.33), (2.40, 3.12), (-0.10, 2.33)]
    board("Centered decorative façade", profile, -0.76, -0.69, teal)
    left_trim = [(-0.10, 2.33), (2.40, 3.12), (2.40, 3.055), (-0.10, 2.265)]
    right_trim = [(2.40, 3.12), (4.90, 2.33), (4.90, 2.265), (2.40, 3.055)]
    board("Left gable trim", left_trim, -0.775, -0.753, chalk)
    board("Right gable trim", right_trim, -0.775, -0.753, chalk)
    decorative_left = [(0.0, 1.68), (2.4, 2.66), (2.4, 2.63), (0.0, 1.65)]
    decorative_right = [(2.4, 2.66), (4.8, 1.876), (4.8, 1.846), (2.4, 2.63)]
    board("Centered painted chevron left", decorative_left, -0.768, -0.761, chalk)
    board("Centered painted chevron right", decorative_right, -0.768, -0.761, chalk)
    cube(
        "Low threshold below the gable",
        (2.4, -0.72, 0.058),
        (5.06, 0.102, 0.116),
        brown,
        0.004,
    )
    cube(
        "Front display apron trim",
        (2.4, -0.787, 1.58),
        (4.97, 0.038, 0.075),
        chalk,
        0.009,
    )


def paving() -> None:
    slab = diffuse("Weathered pavers", (0.40, 0.397, 0.36))
    joints = diffuse("Warm paver joints", (0.294, 0.285, 0.25))
    plaster = diffuse("Garden wall plaster", (0.55, 0.54, 0.44))
    cube(
        "Slab under the aisle and shelter",
        (2.4, 0.05, -0.067),
        (9.8, 10.0, 0.134),
        slab,
        0,
    )
    for index in range(11):
        x = 0.48 * index
        cube("Long paving joint", (x, 0.06, 0.001), (0.007, 5.10, 0.003), joints, 0)
    for y in (
        -2.1,
        -1.58,
        -1.06,
        -0.54,
        -0.02,
        0.50,
        1.02,
        1.54,
        2.06,
        2.58,
        3.10,
        3.62,
    ):
        cube(
            "Transverse paving joint", (2.4, y, 0.001), (5.19, 0.007, 0.003), joints, 0
        )
    cube("Low service yard wall", (2.4, 4.9, 0.57), (8.5, 0.15, 1.13), plaster, 0.007)


def floor_outline(rack: Rack) -> None:
    paint = diffuse(f"{rack.name} floor outline", PALETTES[rack.name])
    width = rack.right - rack.left
    for y in (1.17, 1.91):
        cube(
            "Painted bay crossbar",
            (rack.center, y, 0.004),
            (width + 0.029, 0.029, 0.003),
            paint,
            0,
        )
    for x in (rack.left, rack.right):
        cube("Painted bay long side", (x, 1.54, 0.004), (0.029, 0.711, 0.003), paint, 0)


def rack(item: Rack, x: float, y: float) -> None:
    paint = diffuse(f"{item.name} rack paint", PALETTES[item.name])
    wood = diffuse("Rack shelf board", (0.51, 0.353, 0.183))
    inset = diffuse("Rack lower kick footing", (0.30, 0.271, 0.20))
    width = item.right - item.left
    for corner_x in (x - width / 2 + 0.024, x + width / 2 - 0.024):
        for corner_y in (y - 0.34, y + 0.34):
            cube(
                "Rack corner upright",
                (corner_x, corner_y, item.height / 2),
                (0.048, 0.048, item.height - 0.05),
                paint,
                0.003,
            )
            cube(
                "Rack foot shoe",
                (corner_x, corner_y, 0.025),
                (0.052, 0.054, 0.050),
                inset,
                0.004,
            )
    cube(
        "Rack full top board",
        (x, y, item.height - 0.025),
        (width, 0.740, 0.050),
        paint,
        0.005,
    )
    for z in (0.41, 0.91, 1.35):
        cube("Rack shelf", (x, y, z), (width - 0.012, 0.707, 0.047), wood, 0.006)
        cube(
            "Rack colored front brace",
            (x, y - 0.354, z - 0.026),
            (width, 0.043, 0.045),
            paint,
            0.003,
        )


def orthographic(eye: Point, target: Point, width: float) -> bpy.types.Object:
    photo = perspective(eye, target, 35)
    photo.data.type = "ORTHO"
    photo.data.ortho_scale = width
    return photo


def camera(role: str) -> bpy.types.Object:
    if role == "roof_section":
        return orthographic((2.4, -0.40, 1.53), (2.4, 0.30, 1.53), 5.25)
    if role == "floor_plan":
        bpy.ops.object.camera_add(location=(2.4, 1.58, 1.52), rotation=(0, 0, 0))
        photo = bpy.context.object
        photo.data.type = "ORTHO"
        photo.data.ortho_scale = 5.15
        return photo
    if role == "facade":
        return orthographic((2.4, -0.92, 2.03), (2.4, -0.71, 2.03), 5.24)
    if role == "oracle":
        return orthographic((2.4, -0.52, 1.45), (2.4, 0.58, 1.45), 5.28)
    return orthographic((2.4, -5.13, 1.42), (2.4, -0.82, 1.42), 5.26)


def produce_box(x: float, y: float, z: float, width: float, *, label: str) -> None:
    timber = diffuse("Natural produce crate", (0.46, 0.306, 0.131))
    orange = diffuse("Stored citrus", (0.67, 0.30, 0.041))
    olive = diffuse("Stored green fruit", (0.25, 0.37, 0.107))
    cube(
        f"Clutter {label} crate base",
        (x, y, z + 0.018),
        (width, 0.235, 0.036),
        timber,
        0.004,
    )
    for sign in (-1, 1):
        cube(
            f"Clutter {label} crate side",
            (x + sign * (width / 2 - 0.009), y, z + 0.062),
            (0.018, 0.235, 0.086),
            timber,
            0.004,
        )
        cube(
            f"Clutter {label} crate end",
            (x, y + sign * 0.109, z + 0.062),
            (width, 0.018, 0.086),
            timber,
            0.004,
        )
    for lx, ly, tint in (
        (-0.063, -0.044, orange),
        (0.000, -0.049, orange),
        (0.058, -0.049, olive),
        (-0.039, 0.028, orange),
        (0.030, 0.034, olive),
    ):
        bpy.ops.mesh.primitive_uv_sphere_add(
            segments=14,
            ring_count=8,
            radius=0.034,
            location=(x + lx, y + ly, z + 0.071),
        )
        fruit = bpy.context.object
        fruit.name = f"Clutter {label} fruit"
        fruit.data.materials.append(tint)
        for polygon in fruit.data.polygons:
            polygon.use_smooth = True


def add_clutter(stored_racks: tuple[Rack, ...], *, showcase: bool) -> None:
    bark = diffuse("Tree bark", (0.22, 0.16, 0.10))
    leaves = diffuse("Yard tree foliage", (0.11, 0.23, 0.093))
    shade = diffuse("Dark yard foliage", (0.067, 0.16, 0.087))
    for x, y in ((0.42, 5.72), (4.58, 5.83)):
        trunk = cylinder("Clutter market-yard tree", (x, y, 1.41), 0.087, 2.8, bark)
        trunk.rotation_euler.y = 0.07
        for x_offset, z, radius, surface in (
            (-0.36, 2.85, 0.60, leaves),
            (0.20, 3.07, 0.66, shade),
            (0.45, 2.73, 0.42, leaves),
        ):
            bpy.ops.mesh.primitive_ico_sphere_add(
                subdivisions=2, radius=radius, location=(x + x_offset, y, z)
            )
            crown = bpy.context.object
            crown.name = "Clutter tree crown"
            crown.data.materials.append(surface)
    for x in (0.38, 4.37):
        produce_box(x, 3.77, 0.063, 0.30, label="stored yard")
        produce_box(x + 0.027, 3.79, 0.170, 0.25, label="stored yard")
    for item in stored_racks:
        x, y = (item.center, 1.54) if showcase else (EXTERIOR_CENTERS[item.name], -1.52)
        produce_box(x, y + 0.06, 0.434, 0.23, label="rack")
        produce_box(x, y - 0.02, 0.934, 0.23, label="rack")


def build(state_name: str, *, showcase: bool, dressed: bool = False) -> None:
    left, right, stands, marks = layout(state_name)
    paving()
    roof(left, right)
    frontage()
    for item in marks:
        floor_outline(item)
    if showcase:
        for item in marks:
            rack(item, item.center, 1.54)
    else:
        for item in stands:
            rack(item, EXTERIOR_CENTERS[item.name], -1.52)
    if dressed:
        add_clutter(marks if showcase else stands, showcase=showcase)
    area((2.4, -1.03, 5.51), 5.2, 490)
    area((5.2, 2.22, 4.18), 3.4, 133)


def scene_frame(preset: RenderPreset, world: str, private: bool) -> bpy.types.Scene:
    state = scene()
    configure_render(state, preset.width, preset.height, preset.threads, preset.samples)
    state.world.use_nodes = True
    background = state.world.node_tree.nodes.get("Background")
    background.inputs[0].default_value = (0.48, 0.60, 0.67, 1.0)
    background.inputs[1].default_value = 0.52
    build(world, showcase=private, dressed=preset.background_clutter)
    return state


def view_size(role: str, width: int) -> tuple[int, int]:
    return tuple(round(dimension * width / 1050) for dimension in RESOLUTIONS[role])


def frame_exposure(state: bpy.types.Scene, role: str) -> None:
    state.view_settings.exposure = 1.15 if role == "floor_plan" else 0.0


def measurements(state: bpy.types.Scene) -> Record:
    names = (
        "Continuous eave upright",
        "Fixed knee rail",
        "Indexed knee-rail upright",
        "Low paving curb",
        "Rack full top board",
        "Painted bay long side",
        "Slab under the aisle",
        "Centered decorative façade",
        "Clutter stored yard",
        "Left slope",
        "Right slope",
    )
    bounds = {}
    panels = {}
    for obj in state.objects:
        if obj.type != "MESH" or not obj.name.startswith(names):
            continue
        corners = [obj.matrix_world @ Vector(point) for point in obj.bound_box]
        bounds[obj.name] = [
            [
                round(1000 * extremum(p[axis] for p in corners))
                for extremum in (min, max)
            ]
            for axis in range(3)
        ]
        if obj.name in ("Left slope", "Right slope"):
            panels[obj.name] = [
                [
                    round(1_000_000 * coordinate)
                    for coordinate in obj.matrix_world @ vertex.co
                ]
                for vertex in obj.data.vertices
            ]
    return {"bounds_mm": bounds, "roof_vertices_um": panels}


def session(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    active = None
    state = None
    recorded = {}

    def prepare(capture: Capture) -> bpy.types.Scene:
        nonlocal active, state
        world = CAPTURE_WORLDS[capture.variant]
        tag = (world, capture.private)
        if active != tag:
            active = tag
            state = scene_frame(preset, world, capture.private)
            if not capture.private:
                bpy.context.view_layer.update()
                recorded[capture.variant] = measurements(state)
        role = capture.view.name
        frame_exposure(state, role)
        state.render.resolution_x, state.render.resolution_y = view_size(
            role, preset.width
        )
        photo = camera(role)
        photo.name = role
        return state

    def finish(output: Path, captures: list[RenderedCapture]) -> Record:
        return {
            "case_worlds": CAPTURE_WORLDS,
            "authored_layout": layout,
            "evaluated_geometry": recorded,
            "captures": [
                {
                    "variant": row.capture.variant,
                    "view": row.capture.view.id,
                    "private": row.capture.private,
                    "path": row.capture.relative_path.as_posix(),
                    "sha256": row.sha256,
                }
                for row in captures
            ],
        }

    return CaptureSession(prepare, finish_pool=finish)


def main() -> None:
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--world", choices=STATES, default="base")
    parser.add_argument("--views", nargs="+", choices=VIEWS, default=list(VIEWS))
    parser.add_argument("--threads", type=int, default=4)
    parser.add_argument("--dressed", action="store_true")
    args = parser.parse_args()

    preset = (
        RenderPreset(1260, 720, 11, args.threads, True)
        if args.dressed
        else RenderPreset(1050, 600, 5, args.threads)
    )
    for role in args.views:
        state = scene_frame(preset, args.world, role == "oracle")
        frame_exposure(state, role)
        state.render.resolution_x, state.render.resolution_y = view_size(
            role, preset.width
        )
        render(state, camera(role), args.output / f"{role}.png")


if __name__ == "__main__":
    main()
