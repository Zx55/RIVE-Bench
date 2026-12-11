"""Render physical state variants and bind calibrated features to their meshes."""

from pathlib import Path
from typing import Any

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

from spatial_benchmark.blender import geometry as g
from spatial_benchmark.blender.objects import cube
from spatial_benchmark.dataset.authoring.spec import (
    Capture,
    CaptureSession,
    Record,
    RenderedCapture,
    RenderRequest,
)
from spatial_benchmark.dataset.case import Point, RenderPreset
from spatial_benchmark.dataset.cases.case_022_rainwater_court import fixtures as f
from spatial_benchmark.dataset.cases.case_022_rainwater_court.layout import (
    PIPE_RADIUS,
    ROOMS,
    STAGES,
    WIDTHS,
    WORLDS,
    World,
    conduit,
    film,
    role_world,
)

Scene = bpy.types.Scene
Object = bpy.types.Object


def assemble(
    world: World, request: RenderRequest, preset: RenderPreset
) -> tuple[Scene, list[Object], list[Object], dict[int, Record], tuple[Object, ...]]:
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
    scene.cycles.diffuse_bounces = 0
    scene.cycles.glossy_bounces = 0
    scene.cycles.transparent_max_bounces = 6
    scene.cycles.max_bounces = 3
    scene.cycles.seed = 84
    scene.world.use_nodes = True
    back = scene.world.node_tree.nodes.get("Background")
    back.inputs["Color"].default_value = (0.87, 0.92, 0.98, 1)
    back.inputs["Strength"].default_value = 0.79
    m = f.materials()
    for role in range(1, 8):
        f.gallery(role, world, request.stage != "prototype", request.extra_clutter, m)
    cube(
        "Crossing inspection cover",
        (ROOMS[2], -0.64, film(3, world)[2]),
        (0.95, 0.10, 0.75),
        m["steel"],
        0.018,
    )
    for source in (0, 1):
        path, ranges = conduit(world, source)
        front_ranks = world.route(source)
        stripes = [
            span for idx, span in enumerate(ranges) if front_ranks[idx] == 0 or idx == 1
        ]
        f.hollow(
            f"Continuous circuit {source + 1}",
            path.tolist(),
            PIPE_RADIUS,
            0.016,
            m["pipe"],
            m["trace"],
            stripes,
        )
    fluids, cues = f.source_tanks(world, m)
    readings = {1: cues}
    for stage in range(3):
        readings[stage + 2] = {"tags": f.fixture_tags(stage, world, m)}
    readings[8] = {"pipe_chart_center": (ROOMS[2], -0.155, film(8, world)[2])}
    readings[5] = f.common_terrace(world, m)
    caps = []
    for receiver, role in ((1, 6), (0, 7)):
        liquid_parts, seals, seek = f.receiver_tank(world, receiver, m)
        fluids.extend(liquid_parts)
        caps.extend(seals)
        readings[role] = seek
    return scene, fluids, caps, readings, f.lights()


def point_to_pixel(scene: Scene, eye: Object, point: Point) -> list[float]:
    uv = world_to_camera_view(scene, eye, Vector(point))
    px = [
        round(uv.x * scene.render.resolution_x, 6),
        round((1 - uv.y) * scene.render.resolution_y, 6),
    ]
    if not (
        5 < px[0] < scene.render.resolution_x - 5
        and 5 < px[1] < scene.render.resolution_y - 5
    ):
        raise ValueError(f"Visible survey witness outside frame: {px} for {point}.")
    return px


def project_cues(scene: Scene, eye: Object, payload: Any) -> Any:
    if isinstance(payload, dict):
        return {key: project_cues(scene, eye, value) for key, value in payload.items()}
    if isinstance(payload, list):
        return [project_cues(scene, eye, point) for point in payload]
    return point_to_pixel(scene, eye, payload)


def court(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    current = None
    capture_scene = None
    fluids: list[Object] = []
    caps: list[Object] = []
    cues: dict[int, Record] = {}
    lights: tuple[Object, ...] = ()

    def prepare(capture: Capture) -> Scene:
        nonlocal current, capture_scene, fluids, caps, cues, lights
        role, key = role_world(capture.variant, capture.view.id)
        world = WORLDS[key]
        if key != current:
            capture_scene, fluids, caps, cues, lights = assemble(world, request, preset)
            current = key
        for obj in (*fluids, *caps):
            obj.hide_render = role in (6, 7)
            obj.hide_set(obj.hide_render)
        cover = capture_scene.objects["Crossing inspection cover"]
        cover.hide_render = role == 8
        cover.hide_set(cover.hide_render)
        # A route-dependent shadow would disclose the hidden section around the cover.
        for number in (1, 2):
            capture_scene.objects[f"Continuous circuit {number}"].visible_shadow = (
                role != 3
            )
        f.select_lights(role, world, lights)
        eye = film(role, world)
        cam = g.perspective(eye, (eye[0], 0, eye[2]), capture.view.lens_mm)
        cam.name = capture.view.name
        cam.data.type = "ORTHO"
        cam.data.ortho_scale = WIDTHS[role - 1]
        return capture_scene

    def inspect(scene: Scene, eye: Object, capture: Capture) -> Record:
        role, key = role_world(capture.variant, capture.view.id)
        world = WORLDS[key]
        marks = project_cues(scene, eye, cues[role])
        # Operating covers and all four geometric surfaces disappear only in the drained stage.
        maintenance = role in (6, 7)
        if not all(obj.hide_render == maintenance for obj in (*fluids, *caps)):
            raise ValueError(
                "Operating and drained scenes disagree with physical state."
            )
        return {
            "role": role,
            "world": key,
            "projection_px": marks,
            "operation_caps_closed": not maintenance,
            "eye_m": list(film(role, world)),
            "ortho_width_m": eye.data.ortho_scale,
            "source_terminal_banks": STAGES[role - 2] if role in (2, 3, 4) else None,
            "crossing_cover_removed": scene.objects[
                "Crossing inspection cover"
            ].hide_render,
            "answer": world.answer(),
        }

    def finish(_root: Path, captures: list[RenderedCapture]) -> Record:
        return {
            "authored_layout": layout,
            "stage": request.stage,
            "captures": [
                {
                    "variant": c.capture.variant,
                    "view": c.capture.view.id,
                    "path": c.capture.relative_path.as_posix(),
                    "sha256": c.sha256,
                    "camera": c.camera,
                    "findings": c.findings,
                }
                for c in captures
            ],
        }

    return CaptureSession(prepare, inspect_capture=inspect, finish_pool=finish)
