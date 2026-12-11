"""Render the cabinet and collect direct mesh witnesses for the source photographs."""

from math import radians
from pathlib import Path

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

from spatial_benchmark.blender import geometry as g
from spatial_benchmark.blender.objects import area
from spatial_benchmark.dataset.authoring.spec import (
    Capture,
    CaptureSession,
    Record,
    RenderedCapture,
    RenderRequest,
)
from spatial_benchmark.dataset.case import RenderPreset
from spatial_benchmark.dataset.cases.case_035_bakery_transfer import fixtures as f
from spatial_benchmark.dataset.cases.case_035_bakery_transfer.layout import (
    DROP_RADIUS,
    ENTRY_X,
    FILM,
    FRAME_BOLTS,
    GATE_RADIUS,
    GATE_Z,
    TUB_RIM_Z,
    world_name,
)

Obj = bpy.types.Object
Scene = bpy.types.Scene


def scene_for(
    world: Record, request: RenderRequest, preset: RenderPreset
) -> tuple[Scene, list[Obj], list[Obj]]:
    scene = g.scene()
    g.configure_render(
        scene,
        preset.width,
        preset.height,
        preset.threads,
        request.samples or preset.samples,
    )
    scene.render.image_settings.color_mode = "RGB"
    scene.cycles.seed = 71
    scene.view_settings.exposure = -1.20
    scene.cycles.max_bounces = 2
    scene.cycles.diffuse_bounces = 1
    scene.world.use_nodes = True
    ambient = scene.world.node_tree.nodes.get("Background")
    ambient.inputs["Color"].default_value = (0.82, 0.88, 1.0, 1)
    ambient.inputs["Strength"].default_value = 0.42
    area((0.47, 1.15, 3.75), 2.2, 700)
    area((3.35, 3.95, 4.50), 2.8, 1050)

    graybox = request.stage == "prototype"
    materials = f.palette(graybox)
    f.shop(materials, graybox)
    f.loader(world, materials)
    f.receiver_shell(materials)
    fittings, shutters = f.terminal(world, materials)
    f.tubs(world, materials)
    if request.extra_clutter:
        f.clutter(materials)
    return scene, fittings, shutters


def conceal(parts: list[Obj], hide: bool) -> None:
    for part in parts:
        part.hide_viewport = hide
        part.hide_render = hide


def first_hit(scene: Scene, x: int, y: int, z: int = 6500) -> str:
    result = scene.ray_cast(
        bpy.context.evaluated_depsgraph_get(), f.meters((x, y, z)), (0, 0, -1)
    )
    return result[4].name if result[0] else "none"


def pixels(scene: Scene, camera: Obj, p: tuple[int, int, int]) -> list[float]:
    uv = world_to_camera_view(scene, camera, Vector(f.meters(p)))
    coords = [
        uv.x * scene.render.resolution_x,
        (1 - uv.y) * scene.render.resolution_y,
    ]
    return [round(c, 4) for c in coords]


def centered(
    scene: Scene,
    camera: Obj,
    points: list[tuple[int, int]],
    z: int,
    inset: int = 14,
) -> list[list[float]]:
    coords = [pixels(scene, camera, (x, y, z)) for x, y in points]
    width, height = scene.render.resolution_x, scene.render.resolution_y
    if any(
        not (inset < u < width - inset and inset < v < height - inset)
        for u, v in coords
    ):
        raise ValueError(f"Crop loses or barely clips render witnesses at {coords}.")
    return coords


def loading(scene: Scene, camera: Obj, world: Record) -> Record:
    points = [(x, 349) for x in ENTRY_X]
    hits = [first_hit(scene, x, y) for x, y in points]
    if (
        hits[world["marked_intake"]] != "Yellow marked loading sled"
        or sum(name.startswith("Same-deck roller") for name in hits) != 3
    ):
        raise ValueError(f"Loader ranks are not physically visible: {hits}.")
    x = ENTRY_X[world["marked_intake"]]
    return {
        "intakes_px": centered(scene, camera, points, 1108),
        "sled_center_px": pixels(scene, camera, (x, 349, 1185)),
        "rail_px": centered(scene, camera, [(230, 300), (230, 740)], 1105),
        "intake_hits": hits,
    }


def gate_checks(scene: Scene, world: Record, shutters: list[Obj]) -> Record:
    coverage = {}
    for i, (x, y) in enumerate(world["discharge"], 1):
        name = f"Opaque gate shutter {i}"
        closed = [
            first_hit(scene, x + dx, y + dy)
            for dx in (-90, 0, 90)
            for dy in (-60, 0, 60)
        ]
        if set(closed) != {name}:
            raise ValueError(f"Shutter coverage fails at {name}: {closed}.")

        conceal([shutters[i - 1]], True)
        bpy.context.view_layer.update()
        offsets = (-DROP_RADIUS, 0, DROP_RADIUS)
        sweep = [
            first_hit(scene, x + dx, y + dy, GATE_Z + 90)
            for dx in offsets
            for dy in offsets
        ]
        conceal([shutters[i - 1]], False)
        bpy.context.view_layer.update()
        if len(set(sweep)) != 1 or not sweep[0].endswith(" bottom"):
            raise ValueError(
                f"The reserved source-to-mouth sweep has an obstruction: {sweep}."
            )
        coverage[str(i)] = {"closed_top_hits": closed, "open_grid_hits": sweep}
    return coverage


def gates(scene: Scene, camera: Obj, world: Record, shutters: list[Obj]) -> Record:
    points = [tuple(point) for point in world["discharge"]]
    return {
        "gate_centers_px": centered(scene, camera, points, GATE_Z + 28, 42),
        "gate_radius_px": round(
            (GATE_RADIUS + 15)
            * scene.render.resolution_x
            / (1000 * camera.data.ortho_scale),
            4,
        ),
        "gate_visibility": gate_checks(scene, world, shutters),
    }


def receivers(scene: Scene, camera: Obj, world: Record) -> Record:
    result = {}
    for mouth in world["mouths"]:
        a, b, c, d = (mouth[key] for key in ("left", "right", "near", "far"))
        hx, hy = (a + b) // 2, (c + d) // 2
        label = mouth["label"]
        rim_hits = [
            first_hit(scene, x, y)
            for x, y in ((a - 10, hy), (b + 10, hy), (hx, c - 10), (hx, d + 10))
        ]
        if rim_hits != [
            f"Tub {label} {side} rim" for side in ("left", "right", "near", "far")
        ]:
            raise ValueError(
                f"A required mouth edge of {label} is concealed: {rim_hits}."
            )
        if first_hit(scene, hx, hy) != f"Tub {label} bottom":
            raise ValueError(f"The shutter plate still conceals tub {label}.")
        result[label] = {
            "rim_pixels": centered(
                scene, camera, [(a, c), (b, c), (b, d), (a, d)], TUB_RIM_Z
            ),
            "color_sample_px": pixels(scene, camera, (hx, hy, 434)),
            "rim_hits": rim_hits,
        }
    return {"tub_mouths": result}


def fixed_frame(scene: Scene, camera: Obj) -> Record:
    bolt_hits = [first_hit(scene, x, y + 8) for x, y in FRAME_BOLTS]
    rail_hits = [first_hit(scene, 203, y) for y in (3530, 4380)]
    if (
        bolt_hits != [f"Corner bolt {i}" for i in range(1, 5)]
        or rail_hits != ["Green fixed side rail"] * 2
    ):
        raise ValueError(
            f"Registration features are obstructed: {bolt_hits}, {rail_hits}."
        )
    return {
        "bolt_centers_px": centered(scene, camera, list(FRAME_BOLTS), 1117),
        "green_rail_px": centered(scene, camera, [(203, 3530), (203, 4380)], 1105),
        "bolt_hits": bolt_hits,
        "rail_hits": rail_hits,
    }


def bakery(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    active: str | None = None
    scene: Scene
    fittings: list[Obj] = []
    shutters: list[Obj] = []

    def prepare(capture: Capture) -> Scene:
        nonlocal active, scene, fittings, shutters
        key = world_name(capture.variant, capture.view.id)
        if key != active:
            scene, fittings, shutters = scene_for(
                layout["worlds"][key], request, preset
            )
            active = key
        conceal(fittings + shutters, capture.view.id % 10 == 3)
        return scene

    def inspect(scene: Scene, camera: Obj, capture: Capture) -> Record:
        role = capture.view.id % 10
        _, span, roll = FILM[role]
        camera.data.type = "ORTHO"
        camera.data.ortho_scale = span
        camera.rotation_euler = (0, 0, radians(roll))
        bpy.context.view_layer.update()
        key = world_name(capture.variant, capture.view.id)
        world = layout["worlds"][key]
        if role == 1:
            witnesses = loading(scene, camera, world)
        else:
            witnesses = fixed_frame(scene, camera)
            witnesses |= (
                gates(scene, camera, world, shutters)
                if role == 2
                else receivers(scene, camera, world)
            )
        return witnesses | {
            "world": key,
            "original": role,
            "answer": world["answer"],
            "projection": camera.data.type,
            "camera_normal": list(
                camera.matrix_world.to_quaternion() @ Vector((0, 0, -1))
            ),
            "orthographic_width_m": round(camera.data.ortho_scale, 6),
        }

    def finish(_root: Path, rendered: list[RenderedCapture]) -> Record:
        return {
            "authored_layout": layout,
            "stage": request.stage,
            "extra_clutter": request.extra_clutter,
            "captures_inspected": [
                {
                    "variant": row.capture.variant,
                    "view": row.capture.view.id,
                    "path": row.capture.relative_path.as_posix(),
                    "sha256": row.sha256,
                    "camera": row.camera,
                    "findings": row.findings,
                }
                for row in rendered
            ],
        }

    return CaptureSession(prepare, inspect, finish_pool=finish)
