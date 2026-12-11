"""Render a case camera pool and bind every capture to its private geometry."""

from pathlib import Path

import bpy
from PIL import Image

from spatial_benchmark.blender import geometry
from spatial_benchmark.blender.objects import area, cube
from spatial_benchmark.dataset.artifacts import sha
from spatial_benchmark.dataset.authoring.spec import (
    Capture,
    CaptureSession,
    CaseDefinition,
    Record,
    RenderedCapture,
    RenderRequest,
)
from spatial_benchmark.dataset.case import RenderPreset


def build_scene(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    scene = geometry.scene()
    geometry.configure_render(
        scene, preset.width, preset.height, preset.threads, preset.samples
    )
    materials = {
        kind: geometry.material(kind, color, shader="diffuse")
        for kind, color in {
            "floor": (0.38, 0.37, 0.33),
            "wall": (0.62, 0.58, 0.50),
            "furniture": (0.30, 0.20, 0.13),
            "target": (0.45, 0.34, 0.07),
            "feature": (0.72, 0.41, 0.07),
        }.items()
    }
    for box in layout["boxes"]:
        cube(box["id"], box["center"], box["size"], materials[box["kind"]], 0)

    scene.world.use_nodes = True
    background = scene.world.node_tree.nodes.get("Background")
    background.inputs["Color"].default_value = (0.77, 0.80, 0.86, 1)
    background.inputs["Strength"].default_value = 0.65
    for region in layout["regions"]:
        (x0, y0), (x1, y1) = region["corners"]
        area(((x0 + x1) / 2, (y0 + y1) / 2, 2.65), 1.4, 145)

    def prepare_capture(capture: Capture) -> bpy.types.Scene:
        return scene

    return CaptureSession(prepare_capture)


def save_blend(path: Path) -> None:
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(path), compress=True)


def normalize_capture(path: Path) -> None:
    """Keep decoded camera pixels and discard Blender image metadata."""
    with Image.open(path) as image:
        rgb = image.convert("RGB")
        pixels = Image.frombytes("RGB", rgb.size, rgb.tobytes())

    pixels.save(path, format="PNG")


def capture_pool(
    case: CaseDefinition,
    request: RenderRequest,
    preset: RenderPreset,
    output: Path,
    layout: Record,
) -> tuple[Record, Record]:
    plan = tuple(case.captures(request.stage))
    paths = {capture.relative_path for capture in plan}
    if len(paths) != len(plan):
        raise ValueError("Each capture needs a distinct output path.")
    private = output / "private"
    private.mkdir(parents=True, exist_ok=True)
    for stale in ("captures.json", "world.json", "case-config.json", "assets.json"):
        (private / stale).unlink(missing_ok=True)
    (output / "inputs.json").unlink(missing_ok=True)

    opener = case.hooks.build_scene or build_scene
    session = opener(layout, request, preset)
    rendered = []
    for capture in plan:
        scene = session.prepare_capture(capture)
        view = capture.view
        camera = scene.objects.get(view.name)
        if camera is None:
            camera = geometry.perspective(view.eye, view.look_at, view.lens_mm)
            camera.name = view.name
        elif camera.type != "CAMERA":
            raise ValueError(
                f"View name collides with a non-camera object: {view.name}"
            )
        bpy.context.view_layer.update()

        findings = (
            session.inspect_capture(scene, camera, capture)
            if session.inspect_capture
            else {}
        )
        path = output / capture.relative_path
        geometry.render(scene, camera, path)
        normalize_capture(path)
        rendered.append(
            RenderedCapture(
                capture,
                sha(path.read_bytes()),
                {
                    "name": camera.name,
                    "matrix_world": [list(row) for row in camera.matrix_world],
                    "lens_mm": camera.data.lens,
                },
                findings,
            )
        )
        if session.after_capture:
            session.after_capture(scene, camera, capture, output)

    world = (
        session.finish_pool(output, rendered)
        if session.finish_pool
        else {"authored_layout": layout}
    )
    receipt = {
        "case_id": case.id,
        "stage": request.stage,
        "captures": [
            {
                "variant": item.capture.variant,
                "view": item.capture.view.id,
                "private": item.capture.private,
                "path": item.capture.relative_path.as_posix(),
                "sha256": item.sha256,
                "camera": item.camera,
                "findings": item.findings,
            }
            for item in rendered
        ],
    }
    return receipt, world
