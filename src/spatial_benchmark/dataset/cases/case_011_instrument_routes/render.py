"""Render the timeline of dock transfers and audit the actual visible geometry."""

from math import atan2, ceil, hypot
from pathlib import Path

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Matrix, Vector

from spatial_benchmark.blender import geometry as g
from spatial_benchmark.blender.objects import area
from spatial_benchmark.dataset.authoring.spec import (
    Capture,
    CaptureSession,
    Record,
    RenderedCapture,
    RenderRequest,
)
from spatial_benchmark.dataset.case import Point, RenderPreset
from spatial_benchmark.dataset.cases.case_011_instrument_routes.fixtures import (
    XY,
    Shop,
    badge,
    case_shell,
    coupling,
    palette,
    prism,
    probe,
    threshold,
    trolley,
)
from spatial_benchmark.dataset.cases.case_011_instrument_routes.layout import (
    CENTER,
    FACES,
    OPTIONS,
    SOURCES,
    THRESHOLDS,
    TRACKS,
    State,
    capture_spec,
    schedule,
    state,
)
from spatial_benchmark.dataset.packets.originals import VARIANTS

Scene, Object = bpy.types.Scene, bpy.types.Object


def strip(
    shop: Shop,
    name: str,
    a: XY,
    b: XY,
    height: float,
    width: float,
    depth: float,
    paint: str,
) -> None:
    dx, dy = b[0] - a[0], b[1] - a[1]
    obj = shop.box(
        name,
        ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, height),
        (hypot(dx, dy) + width * 0.75, width, depth),
        paint,
        min(0.006, depth / 4),
    )
    obj.rotation_euler.z = atan2(dy, dx)


def slab(shop: Shop, center: XY, width: float, depth: float) -> None:
    x, y = center
    shop.box("Poured concrete", (x, y, -0.09), (width, depth, 0.18), "slab", 0.012)
    for n in range(1, 1 + int(width / 0.66)):
        v = x - width / 2 + n * 0.66
        strip(
            shop,
            "Expansion joint",
            (v, y - depth / 2 + 0.06),
            (v, y + depth / 2 - 0.06),
            0.002,
            0.008,
            0.004,
            "grout",
        )
    for n in range(1, 1 + int(depth / 0.64)):
        v = y - depth / 2 + n * 0.64
        strip(
            shop,
            "Expansion joint",
            (x - width / 2 + 0.06, v),
            (x + width / 2 - 0.06, v),
            0.002,
            0.008,
            0.004,
            "grout",
        )


def lights(scene: Scene, center: XY, wide: bool) -> None:
    x, y = center
    scene.world.use_nodes = True
    bg = scene.world.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (0.70, 0.77, 0.82, 1)
    bg.inputs["Strength"].default_value = 0.55
    for dx, dy, z, size, w in (
        (-2.1, -0.85, 4.3, 2.7, 870),
        (1.85, 2.1, 4.9, 2.85, 775),
    ):
        if wide:
            z += 1.1
            w *= 1.7
        light = area((x + dx, y + dy, z), size, w)
        light.rotation_euler = (
            (Vector((x, y, 0.5)) - light.location).to_track_quat("-Z", "Y").to_euler()
        )


def store_clutter(shop: Shop, at: XY, variant: int) -> None:
    x, y = at
    for j, tint in enumerate(("tan", "frame", "wood")):
        xx = x + j * 0.29
        yy = y + (0.03 if j % 2 else -0.035)
        z = 0.15 + (j % 2) * 0.06
        shop.box(
            "Unmarked repair-parts tote", (xx, yy, z), (0.25, 0.34, 2 * z), tint, 0.021
        )
        shop.box(
            "Storage tote lid", (xx, yy, 2 * z), (0.257, 0.347, 0.041), "dark", 0.009
        )
        shop.box(
            "Tote recessed handle",
            (xx, yy - 0.175, z + 0.045),
            (0.13, 0.025, 0.055),
            "alloy",
            0.005,
        )
    shop.box(
        "Rubber castered shop mat",
        (x - 0.18, y - 0.36, 0.013),
        (0.51, 0.31, 0.028),
        "mat",
        0.012,
    )
    for i in range(2):
        shop.bolt(
            "Workshop consumable",
            (x - 0.18 + 0.137 * i, y - 0.36, 0.088 + 0.041 * i),
            0.054,
            0.130 + 0.082 * i,
            "teal" if variant % 2 else "red_tile",
        )
        shop.bolt(
            "Consumable metal cap",
            (x - 0.18 + 0.137 * i, y - 0.36, 0.159 + 0.082 * i),
            0.039,
            0.019,
            "alloy",
        )


def room_border(shop: Shop, x: float, y: float, variant: int) -> None:
    paint = "blue_wall" if variant % 2 == 0 else "wall"
    shop.box(
        "Equipment-room knee wall",
        (x, y + 1.94, 0.255),
        (4.74, 0.23, 0.51),
        paint,
        0.009,
    )
    shop.box(
        "Floor service skirting",
        (x, y + 1.813, 0.09),
        (4.70, 0.044, 0.17),
        "alloy",
        0.007,
    )
    for k in range(10):
        p = x - 2.16 + 0.44 * k
        shop.box(
            "Painted anti-slip edge",
            (p, y + 1.70, 0.013),
            (0.27, 0.068, 0.024),
            "paper",
            0.002,
        )


def intake(shop: Shop, origin: XY, data: State, clutter: bool) -> None:
    x, y = origin
    slab(shop, origin, 5.2, 3.9)
    room_border(shop, x, y, 1)
    for i, (dx, dy) in enumerate(((-0.88, 0.64), (0.91, -0.58))):
        center = (x + dx, y + dy)
        trolley(shop, f"Intake cart {i}", center, False, None, 0.879)
        badge(shop, FACES[0][i], (center[0] - 0.725, center[1], 0.918))
        case_shell(shop, center, data.pad_order[i], 1, True, f"intake{i}")
    if clutter:
        store_clutter(shop, (x - 1.81, y - 1.06), 1)


def transfer(shop: Shop, origin: XY, data: State, original: int, clutter: bool) -> None:
    x, y = origin
    slab(shop, origin, 5.6, 4.1)
    room_border(shop, x, y, original)
    phase = original - 2
    mapping = (data.first, data.second)[phase]
    prior = data.trace()[phase]
    for i, dy in enumerate((0.79, -0.77)):
        left, right = (x - 0.96, y + dy), (x + 0.96, y + dy)
        donor = FACES[phase][i]
        recipient = FACES[phase + 1][mapping.index(i)]
        trolley(shop, f"Lock {phase + 1} donor {i}", left, False, None, 0.85)
        trolley(shop, f"Lock {phase + 1} receiver {i}", right, False, None, 0.85)
        badge(shop, donor, (left[0] - 0.75, left[1], 0.898))
        badge(shop, recipient, (right[0] + 0.75, right[1], 0.898))
        case_shell(shop, (left[0] + 0.095, left[1]), prior[i], 1, False, f"load{i}")
        coupling(shop, (x, y + dy), i)
        if original == 3:
            for dx in (-1.98, 1.98):
                shop.box(
                    "Retractable travel stop",
                    (x + dx, y + dy, 0.098),
                    (0.112, 1.01, 0.19),
                    "red_tile",
                    0.012,
                )
    for i in range(11):
        p = x - 2.36 + 0.46 * i
        marker = shop.box(
            "Loading lock safety stripe",
            (p, y, 0.006),
            (0.29, 0.095, 0.007),
            "paper" if original == 2 else "red_tile",
            0.001,
        )
        marker.rotation_euler.z = 0.14
    if clutter:
        store_clutter(shop, (x + 1.59, y + 1.48), original)


def guide(shop: Shop, chain: tuple[XY, ...], choice: int) -> None:
    def channel(x_shift: float, width: float) -> list[XY]:
        lower = [(x + x_shift - width / 2, y) for x, y in chain]
        upper = [(x + x_shift + width / 2, y) for x, y in reversed(chain)]
        return upper + lower

    prism("Shallow track recess", channel(0, 0.83), 0.004, 0.019, shop.materials["mat"])
    for side in (-1, 1):
        prism(
            "Continuous cast rail",
            channel(side * 0.377, 0.041),
            0.017,
            0.065,
            shop.materials["alloy"],
        )

    for j, mark in enumerate(chain[1:-1]):
        tile = shop.box(
            "Fixed lane mark", (*mark, 0.029), (0.064, 0.078, 0.013), "brass", 0.002
        )
        shop.mark(f"path:{choice}:{j}", (*mark, 0.0355), tile)


def corridor(shop: Shop, origin: XY, data: State, clutter: bool) -> None:
    slab(shop, (0, -2.2), 8.8, 6.3)
    for i, chain in enumerate(TRACKS):
        guide(shop, chain, i)
    shop.box(
        "Fork separating fire wall", (0, -1.41, 0.37), (0.42, 4.14, 0.74), "wall", 0.012
    )
    for x in (-3.75, -1.22, 1.22, 3.75):
        shop.box(
            "Masonry test-bay pier",
            (x, -0.39, 0.41),
            (0.23, 0.26, 0.82),
            "blue_wall",
            0.007,
        )
    for x, y, number in THRESHOLDS:
        threshold(shop, x, y, number)
    for i, chain in enumerate(TRACKS):
        x, _ = chain[0]
        y = -3.98
        tag = FACES[2][data.fork[i]]
        trolley(shop, f"Delivery dolly {i}", (x, y), True, tag, 0.862)
        # Both dolly loads lie in a shallow tray over the wheels. The closed
        # shipping shells face fore and aft on the guide and retain their seals.
        case_shell(shop, (x, y + 0.11), data.trace()[-1][i], 1, False, f"dispatch{i}")
    if clutter:
        store_clutter(shop, (-3.24, -3.03), 4)
        store_clutter(shop, (2.66, -3.61), 4)


def dock(shop: Shop, data: State, bay: int, clutter: bool) -> None:
    x, y, pattern = THRESHOLDS[bay]
    gy = CENTER["dock_y"]
    slab(shop, (x, 0.84), 3.88, 3.94)
    guide(shop, ((x, -1.25), (x, gy - 0.52)), bay)
    threshold(shop, x, y, pattern)

    shop.box(
        "Low fixed dock surround", (x, gy, 0.275), (2.11, 1.50, 0.55), "frame", 0.036
    )
    shop.bolt("Dock indexing table hub", (x, gy, 0.425), 0.74, 0.48, "dark")
    shop.bolt("Dock parked rotating platter", (x, gy, 0.756), 0.686, 0.296, "alloy")
    # Two opposite machined stops guide the interchangeable shell positions.
    for sign in (-1, 1):
        p = (x + sign * 0.646, gy)
        keeper = shop.box(
            "Permanent axial docking stop",
            (*p, 0.927),
            (0.077, 0.161, 0.123),
            "probe",
            0.009,
        )
        shop.mark(f"stop:{sign}", (*p, 0.989), keeper)
        shop.bolt("Machined stop bolt", (*p, 0.991), 0.014, 0.008, "paper")
    case_shell(shop, (x, gy), data.trace()[-1][bay], data.yaw[bay], False, "seated")
    for side in (-1, 1):
        r = gy + side * 0.455
        shop.box(
            "Fixed vertical probe gantry survey beam",
            (x, r, 1.381),
            (1.69, 0.032, 0.039),
            "alloy",
            0.006,
        )
        for dx in (-0.82, 0.82):
            shop.box(
                "Fixed probe gantry stanchion",
                (x + dx, r, 0.777),
                (0.039, 0.040, 1.235),
                "frame",
                0.008,
            )
            shop.bolt("Bridge saddle clamp", (x + dx, r, 1.412), 0.028, 0.040, "dark")
    for index in (2 * bay, 2 * bay + 1):
        probe(
            shop,
            OPTIONS[index],
            (x, gy),
            data.probes[index],
            -1 if index % 2 == 0 else 1,
        )

    if clutter:
        wall = -1.32 if bay == 0 else 0.68
        store_clutter(shop, (x + wall, 1.72), bay + 5)
        shop.box(
            "Secondary stock bin bank",
            (x - 1.1, 0.21, 0.25),
            (0.39, 0.47, 0.50),
            "wood",
            0.016,
        )


def px(scene: Scene, camera: Object, point: Point) -> list[float]:
    uv = world_to_camera_view(scene, camera, Vector(point))
    return [
        round(uv.x * scene.render.resolution_x, 3),
        round((1 - uv.y) * scene.render.resolution_y, 3),
    ]


def hit(scene: Scene, camera: Object, point: Point) -> str:
    delta = Vector(point) - camera.location
    world = bpy.context.evaluated_depsgraph_get()
    result = scene.ray_cast(
        world, camera.location, delta.normalized(), distance=delta.length + 0.021
    )
    return result[4].name if result[0] else ""


def perspective_pad(camera: Object, p: Point, z: float) -> int:
    c = camera.location
    return ceil(
        max(abs(p[i] - c[i]) for i in range(2)) * abs(p[2] - z) / (c[2] - p[2]) * 1000
    )


def inspect(
    scene: Scene, camera: Object, shop: Shop, capture: Capture, data: State
) -> Record:
    name, original = capture_spec(capture.view.id)
    marks = {label: px(scene, camera, mark.point) for label, mark in shop.marks.items()}
    visibility = {
        label: hit(scene, camera, mark.point) for label, mark in shop.marks.items()
    }
    projected = {key: px(scene, camera, point) for key, point in shop.probes.items()}
    pad_error = max(
        (
            perspective_pad(camera, mark.point, CENTER["screw_height"])
            for n, mark in shop.marks.items()
            if ":pad" in n
        ),
        default=0,
    )
    probe_error = max(
        (
            perspective_pad(camera, mark.point, CENTER["screw_height"])
            for n, mark in shop.marks.items()
            if n.startswith("probe:")
        ),
        default=0,
    )
    return {
        "control": name,
        "original_view": original,
        "rail_links": list(
            data.first
            if original == 2
            else data.second
            if original == 3
            else data.fork
            if original == 4
            else ()
        ),
        "yaw": data.yaw[original - 5] if original in (5, 6) else None,
        "projected_marks": marks,
        "expected_meshes": {label: mark.mesh for label, mark in shop.marks.items()},
        "first_ray_hits": visibility,
        "hidden_pad_ray_hits": {
            n: hit(scene, camera, p) for n, p in shop.hidden_pads.items()
        },
        "probe_vertical_line_on_pad_plane": projected,
        "pad_to_rim_parallax_mm": pad_error,
        "probe_cap_to_rim_parallax_mm": probe_error,
    }


def setup(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    stage = request.stage
    dressed = stage != "prototype"
    payload: Shop | None = None

    def build(capture: Capture) -> Scene:
        nonlocal payload
        scene = g.scene()
        g.configure_render(
            scene, preset.width, preset.height, preset.threads, preset.samples
        )
        scene.cycles.max_bounces = 2
        scene.cycles.diffuse_bounces = 1
        scene.cycles.glossy_bounces = 1
        scene.cycles.use_denoising = dressed
        scene.render.image_settings.color_mode = "RGB"
        scene.view_settings.look = "AgX - Medium High Contrast"
        scene.view_settings.exposure = -0.66
        _, number = capture_spec(capture.view.id)
        _, origin, _, _ = SOURCES[number - 1]
        lights(scene, origin, number == 4)
        payload = Shop(palette(dressed))
        data = state(capture.variant, capture.view.id)
        clutter = request.extra_clutter
        if number == 1:
            intake(payload, origin, data, clutter)
        elif number in (2, 3):
            transfer(payload, origin, data, number, clutter)
        elif number == 4:
            corridor(payload, origin, data, clutter)
        else:
            dock(payload, data, number - 5, clutter)
        return scene

    def evidence(scene: Scene, camera: Object, capture: Capture) -> Record:
        if payload is None:
            raise RuntimeError(
                "Expected a scene before examining its source observations."
            )
        up_axis = (camera.location - Vector(capture.view.look_at)).normalized()
        right = Vector((1, 0, 0))
        right = (right - up_axis * right.dot(up_axis)).normalized()
        image_up = up_axis.cross(right)
        camera.rotation_euler = (
            Matrix((right, image_up, up_axis)).transposed().to_euler()
        )
        bpy.context.view_layer.update()
        return inspect(
            scene, camera, payload, capture, state(capture.variant, capture.view.id)
        )

    def finish(output: Path, frames: list[RenderedCapture]) -> Record:
        return {
            "authored_layout": layout,
            "stage": stage,
            "extra_clutter": request.extra_clutter,
            "answers": {
                variant: {
                    name: data.answer() for name, data in schedule(variant).items()
                }
                for variant in VARIANTS
            },
            "frames": [
                {
                    "variant": frame.capture.variant,
                    "view": frame.capture.view.id,
                    "sha256": frame.sha256,
                    "path": frame.capture.relative_path.as_posix(),
                    "camera": frame.camera,
                    "findings": frame.findings,
                }
                for frame in frames
            ],
        }

    return CaptureSession(build, evidence, finish_pool=finish)
