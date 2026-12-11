"""Native quilt capture pipeline and evidence visibility receipts."""

from collections.abc import Callable
from pathlib import Path

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

from spatial_benchmark.blender import geometry as g
from spatial_benchmark.dataset.authoring.spec import (
    Capture,
    CaptureSession,
    Record,
    RenderRequest,
    RenderedCapture,
)
from spatial_benchmark.dataset.case import RenderPreset
from spatial_benchmark.dataset.cases.case_013_guest_flat_quilt import fixtures as f
from spatial_benchmark.dataset.cases.case_013_guest_flat_quilt import interior as i
from spatial_benchmark.dataset.cases.case_013_guest_flat_quilt.layout import (
    HALL,
    SETUP,
    SIZE,
    WORLDS,
    capture_state,
    scene_layout,
)

Scene, Object = bpy.types.Scene, bpy.types.Object


def build(
    role: int, key: str, request: RenderRequest, preset: RenderPreset
) -> tuple[Scene, f.Marks]:
    scene = g.scene()
    g.configure_render(scene, *SIZE, preset.threads, request.samples or preset.samples)
    scene.world.color = (0.24, 0.235, 0.218)
    scene.render.image_settings.color_mode = "RGB"
    scene.render.image_settings.compression = 13
    scene.cycles.seed = 4107
    scene.cycles.max_bounces = 2
    c = i.natural_colors()
    i.partitions(c)
    i.furnishing(c, request.extra_clutter)
    x, y = SETUP[role][:2] if role in SETUP else HALL
    i.area("Large indirect window", (x - 1.0, y - 0.82, 5.25), 345, 4.1)
    i.area("Warm ceiling bounce", (x + 1.2, y + 0.77, 4.45), 220, 3.0)
    state = WORLDS[key]
    marks = f.board(role, state, c) if role in SETUP else f.chests(role, state, c)
    bpy.context.view_layer.update()
    return scene, marks


def inspect_marks(scene: Scene, camera: Object, marks: f.Marks) -> Record:
    receipts = {}
    for label, point in marks.items():
        coords = Vector(point)
        unit = world_to_camera_view(scene, camera, coords)
        uv = [round(unit.x * SIZE[0], 4), round((1 - unit.y) * SIZE[1], 4)]
        origin = camera.location
        rel = coords - origin
        hit = scene.ray_cast(
            bpy.context.evaluated_depsgraph_get(),
            origin,
            rel.normalized(),
            distance=rel.length + 0.025,
        )
        receipts[label] = {
            "pixel_xy": uv,
            "depth_m": round(unit.z, 5),
            "in_frame": min(uv[0], SIZE[0] - uv[0], uv[1], SIZE[1] - uv[1]) > 8,
            "first_hit": hit[4].name if hit[0] else None,
            "world_xyz": list(point),
        }
    return receipts


def assembly(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    if layout != scene_layout():
        raise ValueError("Frozen quilt layout disagrees with native geometry.")
    current: f.Marks = {}

    def start(capture: Capture) -> Scene:
        nonlocal current
        role, state = capture_state(capture.variant, capture.view.id)
        scene, current = build(role, state, request, preset)
        return scene

    def review(scene: Scene, camera: Object, capture: Capture) -> Record:
        role, state = capture_state(capture.variant, capture.view.id)
        bpy.context.view_layer.update()
        return {
            "role": role,
            "state": state,
            "rays": inspect_marks(scene, camera, current),
        }

    def finish(root: Path, captures: list[RenderedCapture]) -> Record:
        return {
            "stage": request.stage,
            "layout": layout,
            "captures": [
                {
                    "view": row.capture.view.id,
                    "variant": row.capture.variant,
                    "path": str(row.capture.relative_path),
                    "sha256": row.sha256,
                    "camera": row.camera,
                    "findings": row.findings,
                }
                for row in captures
            ],
        }

    inspect: Callable[[Scene, Object, Capture], Record] = review
    return CaptureSession(start, inspect_capture=inspect, finish_pool=finish)
