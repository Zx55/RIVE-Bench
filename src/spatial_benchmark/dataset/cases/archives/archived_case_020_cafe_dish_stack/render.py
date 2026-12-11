"""Render the café dish-carrier prototype through CPU Cycles."""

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
    BODY_WIDTH,
    CARRIER_HEIGHT,
    CARRIER_X,
    FEET_DEPTH,
    FEET_HEIGHT,
    FEET_LEN,
    LEDGE,
    PACKING_DECK,
    SIDE_INNER,
    SIDE_OUTER,
    SLOT_DEPTH,
    STATES,
    VIEWS,
    WELL_DEPTH,
    WORLDS,
    Receiver,
    layout,
)


Color = tuple[float, float, float]
Point = tuple[float, float, float]
PALETTE = {
    "Burgundy": (0.36, 0.026, 0.044),
    "Olive": (0.173, 0.245, 0.052),
    "Blue": (0.034, 0.184, 0.405),
    "Slate": (0.168, 0.204, 0.217),
}


def diffuse(name: str, tint: Color) -> bpy.types.Material:
    return material(name, tint, shader="diffuse")


def receiver(item: Receiver) -> None:
    coat = diffuse(f"{item.name} molded plastic", PALETTE[item.name])
    darker = tuple(channel * 0.82 for channel in PALETTE[item.name])
    shelf = diffuse(f"{item.name} horizontal side ledges", darker)
    liner = diffuse(f"{item.name} well floor", (0.225, 0.233, 0.218))
    x, rim = item.x, item.rim
    floor = rim - WELL_DEPTH

    cube("Outer basket plinth", (x, 0, 0.313), (0.826, 0.59, 0.026), coat, 0.005)
    cube(
        "Lower support floor",
        (x, 0, floor - 0.011),
        (0.797, 0.544, 0.022),
        liner,
        0.003,
    )
    for side in (-1, 1):
        side_x = x + side * 0.405
        side_top = rim - 0.008
        cube(
            "Side wall",
            (side_x, 0, (side_top + 0.32) / 2),
            (0.018, 0.59, side_top - 0.32),
            coat,
            0.004,
        )
        y = side * 0.282
        cube(
            "Colored basket upper lip",
            (x, y, rim - 0.012),
            (0.828, 0.026, 0.024),
            coat,
            0.005,
        )
        cube(
            "Colored basket floor edge",
            (x, y, floor - 0.011),
            (0.822, 0.026, 0.022),
            coat,
            0.004,
        )
        cube(
            "Colored basket lower edge",
            (x, y, 0.322),
            (0.823, 0.024, 0.028),
            coat,
            0.004,
        )
        rib_top = rim - 0.022
        for rib in (-0.36, -0.24, -0.12, 0, 0.12, 0.24, 0.36):
            cube(
                "Basket vent rib",
                (x + rib, y, (rib_top + 0.320) / 2),
                (0.023, 0.023, rib_top - 0.320),
                coat,
                0.003,
            )

    a, b = item.slots
    half = SLOT_DEPTH / 2
    solid_y = ((-0.271, a - half), (a + half, b - half), (b + half, 0.271))
    for side in (-1, 1):
        rail_x = x + side * (SIDE_INNER + SIDE_OUTER) / 2
        for lower, upper in solid_y:
            cube(
                "Molded seat pad",
                (rail_x, (lower + upper) / 2, rim - 0.015),
                (SIDE_OUTER - SIDE_INNER, upper - lower, 0.030),
                shelf,
                0.002,
            )


def carrier(
    x: float, support: float, feet: tuple[float, float], *, upside_down: bool
) -> None:
    cream = diffuse("Carrier warm ivory", (0.64, 0.603, 0.473))
    shadow = diffuse("Carrier liner", (0.42, 0.386, 0.286))
    metal = diffuse("Brushed carrier runners", (0.22, 0.242, 0.257))
    grip = diffuse("Carrier red grip", (0.58, 0.028, 0.019))

    def piece(
        name: str,
        center: Point,
        dimensions: Point,
        surface: bpy.types.Material,
        edge: float = 0.004,
    ) -> None:
        local_x, local_y, local_z = center
        if upside_down:
            position = (x - local_x, local_y, support + CARRIER_HEIGHT - local_z)
        else:
            position = (x + local_x, local_y, support + local_z)
        cube(name, position, dimensions, surface, edge)

    piece("Dish carrier base", (0, 0, 0.055), (BODY_WIDTH, 0.396, 0.026), shadow)
    for sign in (-1, 1):
        piece(
            "Dish carrier long side",
            (0, sign * 0.199, 0.165),
            (BODY_WIDTH, 0.020, 0.216),
            cream,
        )
        piece(
            "Dish carrier short side",
            (sign * 0.244, 0, 0.165),
            (0.022, 0.396, 0.216),
            cream,
        )
        piece(
            "Dish carrier reinforced lengthwise lip",
            (0, sign * 0.20, 0.286),
            (BODY_WIDTH, 0.031, 0.028),
            cream,
        )
        piece(
            "Dish carrier reinforced end lip",
            (sign * 0.242, 0, 0.286),
            (0.029, 0.402, 0.028),
            cream,
        )

    piece("Red aisle grip", (0.0, -0.235, 0.252), (0.23, 0.073, 0.043), grip, 0.013)
    for y in feet:
        piece(
            "Solid foot runner",
            (0.0, y, FEET_HEIGHT / 2),
            (FEET_LEN, FEET_DEPTH, FEET_HEIGHT),
            metal,
        )


def room() -> None:
    whitewall = diffuse("Café plaster", (0.68, 0.64, 0.56))
    tiles = diffuse("Blue gray backsplash", (0.39, 0.48, 0.49))
    maple = diffuse("Oiled shelf maple", (0.42, 0.244, 0.109))
    gray = diffuse("Concrete floor", (0.52, 0.505, 0.46))
    base = diffuse("Counter end panels", (0.24, 0.28, 0.26))

    cube("Café floor", (-0.2, 0, -0.04), (8, 8, 0.080), gray, 0)
    cube("Back workroom wall", (-0.2, 1.11, 1.52), (7.8, 0.095, 3.04), whitewall, 0)
    cube("Counter backsplash", (-0.2, 1.053, 0.73), (7.8, 0.018, 0.83), tiles, 0)
    cube(
        "Continuous clean service ledge",
        (-0.45, 0.853, LEDGE - 0.020),
        (4.59, 0.394, 0.040),
        maple,
        0.004,
    )
    cube("Low rack support counter", (0, 0, 0.270), (3.39, 0.696, 0.065), maple, 0.006)
    for x in (-1.48, -0.5, 0.5, 1.48):
        cube("Counter leg", (x, 0, 0.12), (0.064, 0.588, 0.237), base, 0.005)
    cube(
        "Preparation deck",
        (CARRIER_X, 0, PACKING_DECK - 0.023),
        (0.86, 0.69, 0.046),
        maple,
        0.006,
    )
    for sign in (-1, 1):
        cube(
            "Preparation stand end",
            (CARRIER_X + sign * 0.362, 0, 0.287),
            (0.070, 0.548, 0.574),
            base,
            0.005,
        )


def orthographic(eye: Point, look: Point, width: float) -> bpy.types.Object:
    photo = perspective(eye, look, 45)
    photo.data.type = "ORTHO"
    photo.data.ortho_scale = width
    return photo


def overhead(x: float, y: float, size: float) -> bpy.types.Object:
    bpy.ops.object.camera_add(location=(x, y, 4.38), rotation=(0.0, 0.0, 0.0))
    photo = bpy.context.object
    photo.data.type = "ORTHO"
    photo.data.ortho_scale = size
    return photo


def camera(role: str) -> bpy.types.Object:
    if role == "feet":
        return overhead(CARRIER_X - 0.05, -0.02, 1.03)
    if role == "receivers":
        return overhead(0.0, -0.01, 3.50)
    if role == "tall_rim":
        return perspective((-1.26, -1.25, 0.60), (-1.26, 0.02, 0.68), 108)
    return orthographic((-0.46, -5.43, 0.82), (-0.46, 0, 0.82), 4.68)


def set_dressing() -> None:
    grout = diffuse("Soft tile grout", (0.47, 0.53, 0.51))
    for z in (0.52, 0.735, 0.95):
        cube(
            "Backsplash horizontal joint",
            (-0.25, 1.042, z),
            (5.4, 0.004, 0.008),
            grout,
            0,
        )
    for index in range(18):
        cube(
            "Backsplash tile joint",
            (-2.78 + index * 0.30, 1.042, 0.73),
            (0.007, 0.004, 0.81),
            grout,
            0,
        )

    white = diffuse("Dishware ivory", (0.67, 0.65, 0.60))
    tea = diffuse("Tea towel woven cotton", (0.27, 0.30, 0.24))
    tin = diffuse("Brushed tin canister", (0.31, 0.32, 0.29))
    cube(
        "Tea towel lower fold",
        (1.55, 0.862, LEDGE + 0.010),
        (0.23, 0.21, 0.020),
        tea,
        0.009,
    )
    cube(
        "Tea towel upper fold",
        (1.55, 0.887, LEDGE + 0.029),
        (0.21, 0.16, 0.019),
        tea,
        0.008,
    )
    for index in range(6):
        x = -1.81 + 0.003 * (index % 2)
        cylinder(
            "Stacked side plate",
            (x, 0.872, LEDGE + 0.007 + index * 0.014),
            0.094,
            0.014,
            white,
        )
    cylinder("Tea canister", (0.30, 0.916, LEDGE + 0.078), 0.060, 0.156, tin)
    cylinder("Tea canister lid", (0.30, 0.916, LEDGE + 0.160), 0.069, 0.018, white)


def build_frame(
    preset: RenderPreset, world: str, *, assembled: bool
) -> bpy.types.Scene:
    state = scene()
    configure_render(state, preset.width, preset.height, preset.threads, preset.samples)
    state.world.use_nodes = True
    background = state.world.node_tree.nodes.get("Background")
    background.inputs[0].default_value = (0.58, 0.61, 0.66, 1.0)
    background.inputs[1].default_value = 0.53

    room()
    if preset.background_clutter:
        set_dressing()
    receivers, feet = layout(world)
    for item in receivers:
        receiver(item)
    if assembled:
        for item in receivers:
            support = item.rim - WELL_DEPTH if item.slots == feet else item.rim
            carrier(item.x, support, feet, upside_down=False)
    else:
        carrier(CARRIER_X, PACKING_DECK, feet, upside_down=True)

    area((-0.10, -0.07, 6.30), 6.6, 625)
    area((1.50, -2.10, 2.75), 3.8, 70)
    return state


def object_bounds(state: bpy.types.Scene) -> Record:
    prefixes = (
        "Colored basket upper lip",
        "Lower support floor",
        "Molded seat pad",
        "Solid foot runner",
        "Dish carrier",
        "Red aisle grip",
        "Side wall",
        "Colored basket floor edge",
        "Preparation deck",
        "Continuous clean service ledge",
    )
    result = {}
    for obj in state.objects:
        if obj.type != "MESH" or not obj.name.startswith(prefixes):
            continue
        corners = [obj.matrix_world @ Vector(point) for point in obj.bound_box]
        result[obj.name] = [
            [
                round(1000 * limit(point[axis] for point in corners))
                for limit in (min, max)
            ]
            for axis in range(3)
        ]
    return result


def view_height(role: str, width: int, height: int) -> int:
    aspect_heights = {"feet": 570, "receivers": 390, "tall_rim": 550}
    return (
        round(width * aspect_heights[role] / 900) if role in aspect_heights else height
    )


def session(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    active = None
    state = None
    bounds = {}

    def prepare(capture: Capture) -> bpy.types.Scene:
        nonlocal active, state
        stage = STATES[capture.variant]
        signature = (stage, capture.private)
        if active != signature:
            active = signature
            state = build_frame(preset, stage, assembled=capture.private)
            if not capture.private:
                bpy.context.view_layer.update()
                bounds[capture.variant] = object_bounds(state)
        role = capture.view.name
        state.render.resolution_y = view_height(role, preset.width, preset.height)
        photo = camera(role)
        photo.name = role
        return state

    def finish(output: Path, captures: list[RenderedCapture]) -> Record:
        return {
            "authored_layout": layout,
            "evaluated_geometry": bounds,
            "capture_states": STATES,
            "captures": [
                {
                    "variant": item.capture.variant,
                    "view": item.capture.view.id,
                    "private": item.capture.private,
                    "path": item.capture.relative_path.as_posix(),
                    "sha256": item.sha256,
                }
                for item in captures
            ],
        }

    return CaptureSession(prepare, finish_pool=finish)


def main() -> None:
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--world", choices=WORLDS, default="base")
    parser.add_argument("--views", nargs="+", choices=VIEWS, default=list(VIEWS))
    parser.add_argument("--threads", type=int, default=4)
    parser.add_argument("--dressed", action="store_true")
    args = parser.parse_args()

    preset = (
        RenderPreset(1152, 525, 11, args.threads, True)
        if args.dressed
        else RenderPreset(900, 410, 5, args.threads)
    )
    for role in args.views:
        state = build_frame(preset, args.world, assembled=(role == "oracle"))
        state.render.resolution_y = view_height(role, preset.width, preset.height)
        render(state, camera(role), args.output / f"{role}.png")


if __name__ == "__main__":
    main()
