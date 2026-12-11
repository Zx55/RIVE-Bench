"""Render the listening desk and measure physical first-hit witnesses."""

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
from spatial_benchmark.dataset.cases.archives.archived_case_003_listening_desk import (
    fixtures as f,
)
from spatial_benchmark.dataset.cases.archives.archived_case_003_listening_desk.layout import (
    BADGES,
    FILMS,
    OPTIONS,
    PLUGS,
    PLUG_Z,
    RADIUS,
    SIZE,
    TURN,
    WORLDS,
    Point,
    Wiring,
    badge,
    cable_at,
    geometry,
    meters,
    overhead,
    role_world,
)


Scene = bpy.types.Scene
Object = bpy.types.Object
WIDTHS = range(280, 741, 10)
SECTIONS = {
    1: tuple(range(132, 311, 8)),
    2: tuple(WIDTHS),
    3: tuple(range(709, 889, 8)),
}


def scene_for(world: Wiring, request: RenderRequest, preset: RenderPreset) -> Scene:
    scene = g.scene()
    g.configure_render(
        scene,
        preset.width,
        preset.height,
        preset.threads,
        request.samples or preset.samples,
    )
    scene.render.image_settings.color_mode = "RGB"
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.exposure = -0.70
    scene.cycles.seed = 81
    scene.cycles.max_bounces = 2
    scene.cycles.diffuse_bounces = 0
    scene.cycles.glossy_bounces = 0
    scene.world.use_nodes = True
    environment = scene.world.node_tree.nodes.get("Background")
    environment.inputs["Color"].default_value = (0.94, 0.97, 1, 1)
    environment.inputs["Strength"].default_value = 0.40
    area((0.52, -0.36, 1.84), 0.85, 18)
    area((0.52, 0.12, 2.4), 1.20, 28)

    colors = f.palette(request.stage == "prototype")
    f.furniture(colors)
    f.controls(world, colors)
    f.patch_routes(world, colors)
    f.rear_panel(world, colors)
    if request.extra_clutter:
        f.clutter(colors)
    return scene


def witnessed(scene: Scene, camera: Object, p: Point, expect: str) -> list[float]:
    world = Vector(meters(p))
    uv = world_to_camera_view(scene, camera, world)
    if not (0.007 < uv.x < 0.993 and 0.007 < uv.y < 0.993):
        raise ValueError(f"Required {expect} witness at {p} leaves the camera: {uv}.")
    direction = camera.matrix_world.to_quaternion() @ Vector((0, 0, -1))
    start = world - direction * (world - camera.location).dot(direction)
    hit = scene.ray_cast(bpy.context.evaluated_depsgraph_get(), start, direction)
    if not hit[0] or hit[4].name != expect:
        raise ValueError(f"Required {expect} at {p} is first hit by {hit[4]}.")
    return [round(uv.x * SIZE[0], 4), round((1 - uv.y) * SIZE[1], 4)]


def clip_points(scene: Scene, camera: Object, bank: int) -> Record:
    return {
        name: witnessed(scene, camera, badge(bank, lane), f"{name} fixed clip badge")
        for lane, name in enumerate(BADGES[bank])
    }


def observation(scene: Scene, camera: Object, role: int, name: str) -> Record:
    world = WORLDS[name]
    traces = [
        [
            witnessed(scene, camera, cable_at(world, lane, x), f"Black lead {lane}")
            for x in SECTIONS[role]
        ]
        for lane in (0, 1)
    ]
    result = {
        "role": role,
        "world": name,
        "answer": world.answer(),
        "jacket_witnesses_px": traces,
        "inlet_badges_px": clip_points(scene, camera, 0) if role <= 2 else {},
        "outlet_badges_px": clip_points(scene, camera, 1) if role >= 2 else {},
        "overhead": overhead(role, name),
    }
    if role == 1:
        result["active_button_px"] = witnessed(
            scene,
            camera,
            (73, (-92, 92)[world.button_lane], 43.5),
            "Yellow button witness",
        )
    if role == 3:
        result["plug_centers_px"] = [
            witnessed(scene, camera, (*p, PLUG_Z), f"Ivory plug center {lane}")
            for lane, p in enumerate(PLUGS)
        ]
        result["copper_markers_px"] = {
            k: witnessed(scene, camera, (*p, 4.8), f"Copper marker {k}")
            for k, p in zip(OPTIONS, world.dots, strict=True)
        }
    return result


def clear_cropped_routes() -> Record:
    first_x, _, first_scale = FILMS[0]
    last_x, _, last_scale = FILMS[2]
    outgoing_x = first_x + SIZE[1] / 2 / first_scale
    incoming_x = last_x - SIZE[1] / 2 / last_scale
    gap = min(TURN[0] - outgoing_x, incoming_x - TURN[1]) - RADIUS
    if gap <= 0:
        raise ValueError(
            "The changed cable envelope could appear in the retained top crops."
        )
    return {
        "retained_crop_endpoints_x_mm": [outgoing_x, incoming_x],
        "separation_mm": gap,
    }


def desk(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    if layout != geometry():
        raise ValueError("The requested scene geometry differs from the authored desk.")
    unchanged_crops = clear_cropped_routes()
    active: str | None = None
    scene: Scene

    def prepare(capture: Capture) -> Scene:
        nonlocal active, scene
        _, name = role_world(capture.variant, capture.view.id)
        if name != active:
            scene = scene_for(WORLDS[name], request, preset)
            active = name
        return scene

    def inspect(scene: Scene, camera: Object, capture: Capture) -> Record:
        role, name = role_world(capture.variant, capture.view.id)
        camera.data.type = "ORTHO"
        camera.data.ortho_scale = SIZE[0] / FILMS[role - 1][2] / 1000
        if overhead(role, name):
            camera.rotation_euler = (0, 0, radians(90) if role != 2 else 0)
        bpy.context.view_layer.update()
        return observation(scene, camera, role, name)

    def finish(_output: Path, entries: list[RenderedCapture]) -> Record:
        return {
            "stage": request.stage,
            "authored_layout": layout,
            "cropped_route_bounds": unchanged_crops,
            "captures": [
                {
                    "variant": entry.capture.variant,
                    "view": entry.capture.view.id,
                    "path": entry.capture.relative_path.as_posix(),
                    "sha256": entry.sha256,
                    "camera": entry.camera,
                    "findings": entry.findings,
                }
                for entry in entries
            ],
        }

    return CaptureSession(prepare, inspect, finish_pool=finish)
