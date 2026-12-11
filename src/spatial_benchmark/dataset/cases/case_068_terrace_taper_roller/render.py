"""Dressed production CPU photographs for the terrace test."""

from math import pi
from pathlib import Path

import bpy
from bpy.types import Object, Scene
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

from spatial_benchmark.blender import geometry as bg
from spatial_benchmark.blender.objects import area
from spatial_benchmark.dataset.authoring.spec import (
    Capture,
    CaptureSession,
    Record,
    RenderRequest,
    RenderedCapture,
)
from spatial_benchmark.dataset.case import RenderPreset

from .fixtures import palette
from .geometry import WORLDS
from .layout import FRAMES, WIDTH, geometry, which
from .scene_parts import axle_fixture, end_fixture, floor_survey, start_fixture


def session(
    plan: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    if plan != geometry():
        raise ValueError("Only the recorded exact rolling plan can be dressed.")
    notes = {}

    def prepare(capture: Capture) -> Scene:
        i, side = which(capture.variant, capture.view.id)
        frame = FRAMES[i]
        design = WORLDS[side]
        scene = bg.scene()
        wide = 1010 if request.stage == "prototype" else WIDTH
        bg.configure_render(
            scene,
            wide,
            round(wide / WIDTH * frame.height),
            preset.threads,
            preset.samples,
        )
        scene.view_settings.look = "AgX - Medium High Contrast"
        scene.view_settings.exposure = -0.18
        scene.cycles.max_bounces = 2
        scene.cycles.transparent_max_bounces = 6
        scene.cycles.seed = 47
        scene.world.use_nodes = True
        sky = scene.world.node_tree.nodes.get("Background")
        sky.inputs["Color"].default_value = (0.48, 0.49, 0.42, 1)
        sky.inputs["Strength"].default_value = 0.57
        if i == 4:
            below = area((-0.66, -0.31, -2.2), 2.35, 54)
            below.rotation_euler = (
                (Vector((0, 0, 0)) - below.location).to_track_quat("-Z", "Y").to_euler()
            )
        else:
            bpy.ops.object.light_add(type="SUN", rotation=(0.30, -0.28, 0.49))
            sun = bpy.context.object
            sun.data.energy = 1.16
            sun.data.angle = 0.60
            top = area((frame.center[0] - 0.65, frame.center[1] + 0.46, 3.5), 2.2, 52)
            top.rotation_euler = (
                (Vector(frame.center) - top.location)
                .to_track_quat("-Z", "Y")
                .to_euler()
            )
        m = palette()
        shade = request.extra_clutter or preset.background_clutter
        if i in (1, 2):
            fields = end_fixture(design, i == 1, m, shade)
        elif i == 3:
            fields = axle_fixture(design, m, shade)
        elif i == 4:
            fields = start_fixture(design, m)
        else:
            fields = floor_survey(design, m, shade)
        c = bg.perspective(capture.view.eye, capture.view.look_at, capture.view.lens_mm)
        c.name = capture.view.name
        c.data.type, c.data.sensor_fit = "ORTHO", "HORIZONTAL"
        c.data.ortho_scale = frame.width
        c.rotation_euler = (pi if frame.observe_below else 0, 0, 0)
        notes[(capture.variant, capture.view.id)] = {
            "role": i,
            "state": side,
            "parts": fields,
        }
        return scene

    def inspect(scene: Scene, c: Object, capture: Capture) -> Record:
        line = notes[(capture.variant, capture.view.id)]
        p = line["parts"]
        w, h = scene.render.resolution_x, scene.render.resolution_y

        def px(q: list[float]) -> list[float]:
            v = world_to_camera_view(scene, c, Vector(q))
            return [round(v.x * w, 6), round((1 - v.y) * h, 6)]

        i = line["role"]
        if i < 3:
            chart = {k: px(p[k]) for k in ("center", "true_edge_probe", "seam")}
        elif i == 3:
            chart = {"shoulders": list(map(px, p["shoulders"]))}
        elif i == 4:
            chart = {k: px(p[k]) for k in ("toe", "tip", "tail", "seam_witness")}
            chart["keys"] = {k: px(v) for k, v in p["keys"].items()}
        else:
            chart = {
                "toe": px(p["toe"]),
                "keys": {k: px(v) for k, v in p["keys"].items()},
                "patches": {
                    k: {n: px(row[n]) for n in ("center", "rim")}
                    for k, row in p["patches"].items()
                },
            }
        if "scale" in p:
            calibrated = p["scale"]
            chart["scale"] = {
                "marks": list(map(px, calibrated["ticks"])),
                "length_m": calibrated["length_m"],
            }
        return line | {
            "camera_type": c.data.type,
            "device": scene.cycles.device,
            "pixel_size": [w, h],
            "readout": chart,
        }

    def finish(_root: Path, results: list[RenderedCapture]) -> Record:
        return {
            "authored_layout": plan,
            "stage": request.stage,
            "captures": [
                {
                    "variant": r.capture.variant,
                    "view": r.capture.view.id,
                    "path": r.capture.relative_path.as_posix(),
                    "sha256": r.sha256,
                    "findings": r.findings,
                }
                for r in results
            ],
        }

    return CaptureSession(prepare, inspect, finish_pool=finish)
