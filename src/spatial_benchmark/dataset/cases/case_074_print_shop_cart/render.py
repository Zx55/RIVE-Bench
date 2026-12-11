"""Render the workshop camera prototype with CPU Cycles."""

from argparse import ArgumentParser
from math import pi
from pathlib import Path
from random import Random

import bpy
from bpy_extras.object_utils import world_to_camera_view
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
    BODY_X,
    BODY_Y,
    HANDLE_X,
    HANDLE_Y,
    HANDLE_Z,
    LAYOUT_CAMERA,
    LAYOUT_TARGET,
    ORDERS,
    PANEL_DEPTHS,
    PANEL_HALF_DEPTH,
    PANEL_X,
    PANEL_Z,
    PROTOTYPE_CAMERAS,
    RAIL_END,
    RAISED_PANELS_Z,
    SHORT_HANDLE_TIP,
    STOP_NEAR,
    STATES,
    WHEEL_RADIUS,
    WHEEL_X,
    WHEEL_Y,
)


Color = tuple[float, float, float]
PALETTES = {
    "Orange": ((0.55, 0.19, 0.038), (0.82, 0.58, 0.13), (0.46, 0.075, 0.014)),
    "Teal": ((0.035, 0.32, 0.29), (0.24, 0.59, 0.51), (0.024, 0.17, 0.18)),
    "Cream": ((0.65, 0.55, 0.34), (0.83, 0.73, 0.49), (0.31, 0.16, 0.17)),
}


def diffuse(name: str, tint: Color) -> bpy.types.Material:
    return material(name, tint, shader="diffuse")


def parts_around_grip(
    name: str,
    y: float,
    thickness: float,
    x_edges: tuple[float, float],
    z_edges: tuple[float, float],
    paint: bpy.types.Material,
    grip_padding: float,
) -> None:
    xlo, xhi = x_edges
    zlo, zhi = z_edges
    gx0, gx1 = -0.819 - grip_padding, -0.706 + grip_padding
    gz0, gz1 = 1.247 - grip_padding, 1.341 + grip_padding
    tiles = (
        (xlo, xhi, zlo, gz0),
        (xlo, xhi, gz1, zhi),
        (xlo, gx0, gz0, gz1),
        (gx1, xhi, gz0, gz1),
    )
    for left, right, lower, upper in tiles:
        cube(
            name,
            ((left + right) / 2, y, (lower + upper) / 2),
            (right - left, thickness, upper - lower),
            paint,
            0,
        )


def panel(depth: float, paint: str, frame: bpy.types.Material) -> None:
    finish, light, dark = [
        diffuse(f"{paint} print color {index}", tint)
        for index, tint in enumerate(PALETTES[paint])
    ]
    z = PANEL_Z.middle
    parts_around_grip(
        f"{paint} panel support",
        depth,
        0.027,
        (-0.974, 0.974),
        (0.395, 1.895),
        frame,
        0,
    )
    for horizontal in (PANEL_Z.lo + 0.026, PANEL_Z.hi - 0.026):
        cube(
            "Neutral opaque panel cap",
            (0, depth, horizontal),
            (PANEL_X.length, 2 * PANEL_HALF_DEPTH, 0.052),
            frame,
            0.002,
        )
    edge = diffuse("Light neutral panel edge", (0.52, 0.54, 0.54))
    for vertical in (PANEL_X.lo + 0.023, PANEL_X.hi - 0.023):
        cube(
            "Anodized vertical panel frame",
            (vertical, depth, z),
            (0.046, 2 * PANEL_HALF_DEPTH, PANEL_Z.length - 0.104),
            edge,
            0.002,
        )

    for side in (-1, 1):
        face_y = depth + side * 0.016
        parts_around_grip(
            f"{paint} face",
            face_y,
            0.005,
            (-0.955, 0.955),
            (0.421, 1.869),
            finish,
            0.004,
        )
        art_y = face_y + side * 0.003
        cube(
            f"{paint} long upper stroke",
            (0.115, art_y, 1.296),
            (1.62, 0.001, 0.049),
            light,
            0,
        )
        cube(
            f"{paint} long lower stroke",
            (0.0, art_y, 1.100),
            (1.84, 0.001, 0.038),
            dark,
            0,
        )
        cube(
            f"{paint} short third stroke",
            (-0.33, art_y, 0.985),
            (1.09, 0.001, 0.029),
            light,
            0,
        )


def rack(order: tuple[str, str, str]) -> None:
    aluminum = diffuse("Rack aluminum", (0.30, 0.32, 0.32))
    shelf = diffuse("Frame shelving", (0.17, 0.20, 0.22))
    for depth, paint in zip(PANEL_DEPTHS, order, strict=True):
        panel(depth, paint, aluminum)
        cube(
            "Wall-mounted hoist track",
            (-0.5525, depth, 2.08),
            (2.825, 0.043, 0.062),
            shelf,
            0.004,
        )
        for x in (-0.84, 0.82):
            cube(
                "Hanging clip",
                (x, depth, 1.999),
                (0.044, 0.029, 0.154),
                aluminum,
                0.004,
            )
        cube(
            "Rack support post",
            (-1.89, depth, 1.05),
            (0.075, 0.072, 2.10),
            shelf,
            0.004,
        )
        cube(
            "Rack floor plate",
            (-1.89, depth, 0.027),
            (0.205, 0.17, 0.054),
            aluminum,
            0.006,
        )


def cart(shortened: bool) -> None:
    enamel = diffuse("Trolley blue enamel", (0.071, 0.141, 0.227))
    metal = diffuse("Trolley chrome", (0.38, 0.41, 0.44))
    rubber = diffuse("Wheel rubber", (0.035, 0.038, 0.043))
    handle_metal = diffuse("Brushed aluminum handle bars", (0.71, 0.72, 0.74))
    grip = diffuse("Plum handle grip", (0.37, 0.028, 0.18))

    for z in (0.20, 0.64):
        cube(
            "Trolley deck",
            (BODY_X.middle, BODY_Y.middle, z),
            (BODY_X.length, BODY_Y.length, 0.04),
            enamel,
            0.008,
        )
        for x in (BODY_X.lo + 0.01, BODY_X.hi - 0.01):
            cube(
                "Trolley steel tray lip",
                (x, BODY_Y.middle, z + 0.03),
                (0.019, 0.79, 0.059),
                enamel,
                0.006,
            )

    for x in (1.25, 1.61):
        for y in (BODY_Y.lo + 0.07, BODY_Y.hi - 0.07):
            cube("Tray riser", (x, y, 0.43), (0.028, 0.028, 0.476), metal, 0.004)

    side = SHORT_HANDLE_TIP if shortened else HANDLE_X.lo
    for y in (HANDLE_Y.lo + 0.02, HANDLE_Y.hi - 0.02):
        tube = cube(
            "Side handle bar",
            ((side + HANDLE_X.hi) / 2, y, HANDLE_Z),
            (max(0.013, HANDLE_X.hi - side), 0.022, 0.027),
            handle_metal,
            0.006,
        )
        tube.name = "Exposed side handle bar"
    cube(
        "Side handle grab",
        (side + 0.015, HANDLE_Y.middle, HANDLE_Z),
        (0.030, HANDLE_Y.length, 0.041),
        grip,
        0.010,
    )

    for x in WHEEL_X:
        for y in WHEEL_Y:
            wheel = cylinder(
                "Trolley wheel", (x, y, 0.082), WHEEL_RADIUS, 0.031, rubber
            )
            wheel.rotation_euler.y = pi / 2
            cube("Wheel bracket", (x, y, 0.121), (0.033, 0.046, 0.103), metal, 0.004)


def workshop() -> None:
    concrete = diffuse("Light concrete", (0.43, 0.40, 0.35))
    wall = diffuse("Painted workshop wall", (0.63, 0.62, 0.54))
    rail = diffuse("Dark guide rails", (0.17, 0.19, 0.20))
    stop = diffuse("White floor stop", (0.81, 0.79, 0.71))
    trim = diffuse("Wood skirt", (0.23, 0.15, 0.079))
    cube("Concrete workshop floor", (0, 0, -0.06), (9, 8, 0.12), concrete, 0)
    cube("Far workshop wall", (0.3, 1.81, 1.55), (7.8, 0.10, 3.10), wall)
    cube("Left workshop wall", (-2.38, 0.65, 1.55), (0.10, 2.30, 3.10), wall)
    cube("Far wall baseboard", (0.3, 1.745, 0.072), (7.7, 0.025, 0.14), trim)
    for x in WHEEL_X:
        ends = (RAIL_END, 0.35)
        cube(
            "Cart guide rail",
            (x, sum(ends) / 2, 0.016),
            (0.044, ends[1] - ends[0], 0.032),
            rail,
            0.004,
        )
    cube(
        "White stopping crossbar",
        (1.43, STOP_NEAR + 0.025, 0.130),
        (0.39, 0.05, 0.260),
        stop,
        0.004,
    )
    cube(
        "White stop side stripe",
        (1.43, STOP_NEAR + 0.025, 0.261),
        (0.35, 0.015, 0.002),
        rail,
        0,
    )


def camera(role: str, world: str, *, retained: bool = True) -> bpy.types.Object:
    if role in {"overlap_first", "overlap_second"}:
        first_index = 0 if role == "overlap_first" else 1
        if retained and world == "without_first" and role == "overlap_second":
            first_index = 0
        if retained and world == "without_second" and role == "overlap_first":
            first_index = 1
        y = PANEL_DEPTHS[first_index]
        dz = RAISED_PANELS_Z if world == "without_height" else 0.0
        photo = perspective((-4.98, y - 5, 4.698 + dz), (-0.98, y, 1.347 + dz), 55)
        photo.data.type = "ORTHO"
        photo.data.ortho_scale = 0.495
        return photo

    if role == "layout":
        photo = perspective(LAYOUT_CAMERA, LAYOUT_TARGET, 42)
        photo.rotation_euler = (0.0, 0.0, 0.0)
        photo.data.type = "ORTHO"
        photo.data.ortho_scale = 3.95
        return photo

    if role == "height":
        photo = perspective((3.0, -0.62, 0.98), (0.0, -0.62, 0.98), 55)
        photo.data.type = "ORTHO"
        photo.data.ortho_scale = 2.96
        return photo

    return perspective((-2.65, -4.20, 2.86), (0.58, -0.32, 0.91), 41)


def illumination(state: bpy.types.Scene) -> None:
    state.world.use_nodes = True
    background = state.world.node_tree.nodes.get("Background")
    background.inputs[0].default_value = (0.56, 0.58, 0.62, 1.0)
    background.inputs[1].default_value = 0.54
    bpy.ops.object.light_add(type="SUN", location=(-3.6, -4.5, 3.5))
    daylight = bpy.context.object
    daylight.name = "High workshop window daylight"
    daylight.data.energy = 1.15
    daylight.data.angle = 0.30
    daylight.rotation_euler = (
        Vector((3.6, 4.5, -3.5)).to_track_quat("-Z", "Y").to_euler()
    )
    area((1.5, -1.61, 2.83), 3.5, 22)


def background_props() -> None:
    oak = diffuse("Workshop plywood", (0.42, 0.26, 0.13))
    green = diffuse("Ink shelf enamel", (0.18, 0.24, 0.17))
    white = diffuse("Stacked paper", (0.77, 0.73, 0.62))
    red = diffuse("Tin enamel", (0.38, 0.11, 0.06))
    black = diffuse("Steel stool legs", (0.07, 0.081, 0.085))
    cube(
        "Clutter small birch bench",
        (-1.67, 0.66, 0.77),
        (0.53, 0.39, 0.045),
        oak,
        0.009,
    )
    for x in (-1.87, -1.46):
        for y in (0.51, 0.81):
            cube(
                "Clutter workbench leg",
                (x, y, 0.372),
                (0.048, 0.048, 0.745),
                oak,
                0.003,
            )
    for index in range(4):
        obj = cube(
            "Clutter stack of cut paper",
            (-1.61 + 0.005 * index, 0.64, 0.795 + 0.008 * index),
            (0.31, 0.21, 0.007),
            white,
            0.002,
        )
        obj.rotation_euler.z = (index - 1) * 0.08
    for x, y, height, tint in ((-1.87, 0.65, 0.085, red), (-1.81, 0.77, 0.11, green)):
        cylinder("Clutter ink tin", (x, y, 0.79 + height / 2), 0.039, height, tint)
        cylinder("Clutter ink tin lid", (x, y, 0.79 + height), 0.041, 0.007, black)

    cylinder("Clutter work stool seat", (-1.34, -1.44, 0.46), 0.177, 0.027, oak)
    for x in (-1.44, -1.24):
        for y in (-1.54, -1.34):
            cylinder("Clutter stool leg", (x, y, 0.22), 0.016, 0.44, black)

    cube(
        "Aisle workroom wall",
        (1.6, -3.34, 1.40),
        (5.0, 0.10, 2.80),
        diffuse("Aisle plaster", (0.54, 0.53, 0.47)),
    )
    cube("Clutter plywood cubby", (1.74, -2.80, 0.30), (0.62, 0.40, 0.56), oak, 0.009)
    cube("Clutter cubby inset", (1.74, -2.588, 0.30), (0.49, 0.024, 0.39), green, 0.007)
    rng = Random(76)
    for index in range(5):
        x = 1.49 + 0.09 * index
        cube(
            "Clutter ink sample booklet",
            (x, -2.78 + rng.uniform(-0.05, 0.05), 0.587),
            (0.078, 0.17, 0.010),
            (green, white, red)[index % 3],
            0.002,
        ).rotation_euler.z = rng.uniform(-0.16, 0.16)


def build_frame(preset: RenderPreset, variant: str) -> bpy.types.Scene:
    state = scene()
    configure_render(state, preset.width, preset.height, preset.threads, preset.samples)
    workshop()
    fixed = set(state.objects)
    rack(ORDERS[variant])
    if variant == "without_height":
        for obj in set(state.objects) - fixed:
            if obj.name.startswith("Rack support post"):
                obj.dimensions.z += RAISED_PANELS_Z
                obj.location.z += RAISED_PANELS_Z / 2
            elif not obj.name.startswith("Rack floor plate"):
                obj.location.z += RAISED_PANELS_Z
    cart(variant == "without_layout")
    if preset.background_clutter:
        background_props()
    illumination(state)
    return state


def bounds(state: bpy.types.Scene) -> Record:
    relevant = (
        "Neutral opaque panel cap",
        "Anodized vertical panel frame",
        "Rack support post",
        "Rack floor plate",
        "Wall-mounted hoist track",
        "Hanging clip",
        "Trolley deck",
        "Trolley steel tray lip",
        "Tray riser",
        "Exposed side handle bar",
        "Side handle grab",
        "White stopping crossbar",
        "Cart guide rail",
        "Clutter",
        "Aisle workroom wall",
    )
    receipt = {}
    for obj in state.objects:
        if obj.type != "MESH" or not obj.name.startswith(relevant):
            continue
        corners = [obj.matrix_world @ Vector(point) for point in obj.bound_box]
        receipt[obj.name] = [
            [round(1000 * limit(p[axis] for p in corners)) for limit in (min, max)]
            for axis in range(3)
        ]
    return receipt


def camera_marks(state: bpy.types.Scene, photo: bpy.types.Object) -> Record:
    def point(mark: tuple[float, float, float]) -> list[float]:
        u, v, _ = world_to_camera_view(state, photo, Vector(mark))
        return [
            round(u * state.render.resolution_x, 3),
            round((1 - v) * state.render.resolution_y, 3),
        ]

    basis = photo.rotation_euler.to_matrix()
    return {
        "projection": photo.data.type,
        "camera_basis": [[round(value, 8) for value in row] for row in basis],
        "cap_band_centers_px": [point((0.0, y, 2.111)) for y in PANEL_DEPTHS],
        "handle_screen_reach": point((HANDLE_X.lo, HANDLE_Y.middle, HANDLE_Z)),
        "handle_start_end_y": [
            point((HANDLE_X.lo, y, HANDLE_Z)) for y in (HANDLE_Y.lo, HANDLE_Y.hi)
        ],
        "nose_y": point((BODY_X.middle, BODY_Y.hi, 0.66)),
        "stop_y": point((BODY_X.middle, STOP_NEAR, 0.26)),
        "near_panel_right_edge": [
            point((PANEL_X.hi, PANEL_DEPTHS[0], z)) for z in (PANEL_Z.lo, PANEL_Z.hi)
        ],
    }


def frame_lighting(state: bpy.types.Scene, role: str) -> None:
    state.view_settings.exposure = 0.8 if role == "layout" else 0.0


def view_height(role: str, width: int, height: int) -> int:
    return round(width * 356 / 760) if role.startswith("overlap_") else height


def session(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    active = None
    state = None
    evaluated = {}

    def prepare(capture: Capture) -> bpy.types.Scene:
        nonlocal active, state
        stage = STATES[capture.variant]
        if active != stage:
            active = stage
            state = build_frame(preset, stage)
            bpy.context.view_layer.update()
            evaluated[capture.variant] = bounds(state)
        role = capture.view.name
        frame_lighting(state, role)
        state.render.resolution_y = view_height(role, preset.width, preset.height)
        photo = camera(role, stage, retained=False)
        photo.name = role
        return state

    def inspect(
        state: bpy.types.Scene, photo: bpy.types.Object, capture: Capture
    ) -> Record:
        return (
            camera_marks(state, photo)
            if capture.view.name == "layout"
            else {"role": capture.view.name}
        )

    def finish(output: Path, captures: list[RenderedCapture]) -> Record:
        return {
            "authored_layout": layout,
            "evaluated_geometry": evaluated,
            "capture_states": STATES,
            "captures": [
                {
                    "variant": item.capture.variant,
                    "view": item.capture.view.id,
                    "private": item.capture.private,
                    "path": item.capture.relative_path.as_posix(),
                    "sha256": item.sha256,
                    "findings": item.findings,
                }
                for item in captures
            ],
        }

    return CaptureSession(prepare, inspect, finish_pool=finish)


def main() -> None:
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--variant", choices=tuple(ORDERS), default="base")
    parser.add_argument("--threads", type=int, default=4)
    parser.add_argument("--dressed", action="store_true")
    parser.add_argument(
        "--views", nargs="+", choices=PROTOTYPE_CAMERAS, default=list(PROTOTYPE_CAMERAS)
    )
    args = parser.parse_args()

    preset = (
        RenderPreset(1040, 700, 12, args.threads, True)
        if args.dressed
        else RenderPreset(760, 516, 5, args.threads)
    )
    state = build_frame(preset, args.variant)
    for role in args.views:
        frame_lighting(state, role)
        state.render.resolution_y = view_height(role, preset.width, preset.height)
        render(state, camera(role, args.variant), args.output / f"{role}.png")


if __name__ == "__main__":
    main()
