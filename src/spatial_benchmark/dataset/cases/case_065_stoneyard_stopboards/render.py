"""Prepare the shared world and native CPU original-only photographs."""

from pathlib import Path

import bpy
from bpy.types import Object, Scene
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Matrix, Vector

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

from .forms import palette
from .geometry import WORLD
from .instruments import feeder, reservoir, storage
from .layout import FRAMES, WIDTH, geometry, which
from .yard import gallery, yard


def session(
    plan: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    if plan != geometry():
        raise ValueError("The stoneyard stage requests another spatial layout.")
    memo = {}

    def prepare(capture: Capture) -> Scene:
        role, state = which(capture.variant, capture.view.id)
        frame = FRAMES[role]
        scene = bg.scene()
        width = 1024 if request.stage == "prototype" else WIDTH
        bg.configure_render(
            scene,
            width,
            round(width / WIDTH * frame.height),
            preset.threads,
            preset.samples,
        )
        scene.view_settings.look = "AgX - Medium High Contrast"
        scene.view_settings.exposure = -0.12
        scene.cycles.seed = 19
        scene.cycles.max_bounces = 3
        scene.world.use_nodes = True
        env = scene.world.node_tree.nodes.get("Background")
        env.inputs["Color"].default_value = (0.56, 0.59, 0.51, 1)
        env.inputs["Strength"].default_value = 0.58
        bpy.ops.object.light_add(type="SUN", rotation=(0.49, -0.45, 0.71))
        bpy.context.object.data.energy = 1.17
        bpy.context.object.data.angle = 0.49
        a = area((frame.center[0] + 1.1, frame.center[1] - 7.1, 6.8), 8.5, 210)
        a.rotation_euler = (
            (Vector(frame.center) - a.location).to_track_quat("-Z", "Y").to_euler()
        )
        m = palette()
        w = WORLD[state]
        dress = request.extra_clutter or preset.background_clutter
        if role == 1:
            data = feeder(w, m, dress)
        elif role in (2, 3):
            data = yard(w, role, m, dress)
        elif role == 4:
            data = reservoir(w, m, dress)
        elif role == 5:
            data = gallery(w, m, dress)
        else:
            data = storage(m, dress)
        cam = bg.perspective(
            capture.view.eye, capture.view.look_at, capture.view.lens_mm
        )
        cam.name = capture.view.name
        cam.data.type = "ORTHO"
        cam.data.sensor_fit = "HORIZONTAL"
        cam.data.ortho_scale = frame.width_m
        cam.rotation_euler = Matrix(frame.basis()).transposed().to_euler()
        memo[(capture.variant, capture.view.id)] = {
            "role": role,
            "state": state,
            "parts": data,
        }
        return scene

    def inspect(scene: Scene, cam: Object, capture: Capture) -> Record:
        text = memo[(capture.variant, capture.view.id)]
        d = text["parts"]
        role = text["role"]
        width, height = scene.render.resolution_x, scene.render.resolution_y

        def pixel(p: list[float]) -> list[float]:
            result = world_to_camera_view(scene, cam, Vector(p))
            return [round(result.x * width, 5), round((1 - result.y) * height, 5)]

        if role == 1:
            schema = {
                k: list(map(pixel, d[k])) for k in ("test_paths", "physical_couplings")
            }
        elif role in (2, 3):
            schema = {
                k: {"ruler": list(map(pixel, v["ruler"])), "lip": pixel(v["lip"])}
                for k, v in d["staffs"].items()
            }
            schema["board_labels"] = {
                k: pixel(v) for k, v in d["candidate_centers"].items()
            }
        elif role == 4:
            schema = {
                "ruler": list(map(pixel, d["ruler"])),
                "liquid": pixel(d["liquid"]),
                "water_sample_line": list(map(pixel, d["water_sample_line"])),
            }
        elif role == 5:
            schema = {
                k: list(map(pixel, d[k])) for k in ("loop_centers", "seat_centers")
            }
            schema["ports"] = {k: pixel(v) for k, v in d["ports"].items()}
        else:
            schema = {}
        return text | {
            "readout": schema,
            "camera_type": cam.data.type,
            "render_device": scene.cycles.device,
            "size": [width, height],
        }

    def finish(_output: Path, results: list[RenderedCapture]) -> Record:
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
