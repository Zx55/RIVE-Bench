"""Native square-on captures and ray audit for the hide's separate sight test."""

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
from spatial_benchmark.dataset.cases.archives.archived_case_022_wildlife_hide_sightlines import (
    fixtures as f,
)
from spatial_benchmark.dataset.cases.archives.archived_case_022_wildlife_hide_sightlines.case import (
    position,
)
from spatial_benchmark.dataset.cases.archives.archived_case_022_wildlife_hide_sightlines.layout import (
    EXPECTED,
    WORLDS,
    World,
    capture_state,
    scene_layout,
)

Scene, Object = bpy.types.Scene, bpy.types.Object


def lighting(scene: Scene) -> None:
    scene.world.use_nodes = True
    sky = scene.world.node_tree.nodes.get("Background")
    sky.inputs["Color"].default_value = (0.80, 0.87, 1.0, 1)
    sky.inputs["Strength"].default_value = 0.48
    bpy.ops.object.light_add(type="SUN", location=(0, 0, 8.3))
    sun = bpy.context.object
    sun.name = "High overcast sun"
    sun.data.energy = 1.55
    sun.data.angle = 0.012


def environment(
    request: RenderRequest, preset: RenderPreset
) -> tuple[Scene, f.Palette]:
    scene = g.scene()
    g.configure_render(
        scene,
        preset.width,
        preset.height,
        preset.threads,
        request.samples or preset.samples,
    )
    scene.view_settings.view_transform = "Standard"
    scene.render.image_settings.color_mode = "RGB"
    scene.render.image_settings.compression = 8
    scene.cycles.seed = 44411
    scene.cycles.max_bounces = 1
    scene.cycles.use_denoising = request.stage != "prototype"
    lighting(scene)
    return scene, f.palette(request.stage != "prototype")


def staged_world(
    role: int, world: World, request: RenderRequest, preset: RenderPreset
) -> tuple[Scene, f.Marks]:
    scene, materials = environment(request, preset)
    if role <= 2:
        f.board_on_frame(
            "Local level timber platform",
            world,
            role,
            0,
            2.98,
            -0.06,
            (5.71, 10.0, 0.12),
            materials["flooring"],
        )
        f.backdrop(materials, role, 0, world)
        return scene, f.side_frame(world, role, materials, False) | f.bead(
            world, materials
        )

    f.deck(materials, role)
    f.planting(materials, request.extra_clutter)
    marks = f.datum(materials, role)
    if role == 3:
        f.cover(world, materials)
        marks |= f.side_frame(world, 1, materials, True) | f.side_frame(
            world, 2, materials, True
        )
        f.bead(world, materials)
        marks["target"] = (world.target, None)
    elif role == 4:
        f.cover(world, materials)
        f.side_frame(world, 1, materials, True)
        f.side_frame(world, 2, materials, True)
        marks |= f.stations(world, materials, role)
        for name, face in (("front", world.front), ("rear", world.rear)):
            marks |= {
                key: info
                for key, info in f.baffle(name, face, materials).items()
                if key.startswith("face.")
            }
    elif role == 5:
        f.backdrop(materials, role, 2.08, world)
        marks |= f.stations(world, materials, role)
    else:
        kind, face = ("front", world.front) if role == 6 else ("rear", world.rear)
        f.backdrop(materials, role, face[1] + 0.23, world)
        marks |= {
            key: info
            for key, info in f.baffle(kind, face, materials).items()
            if not key.startswith("face.")
        }
    return scene, marks


def orthographic(capture: Capture, role: int, world: World) -> Object:
    eye, aim, width = position(role, world)
    cam = g.perspective(eye, aim, 35)
    cam.name = capture.view.name
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = width
    if role in (3, 4):
        cam.rotation_euler = (0, 0, 0)
    return cam


def initial_hit(
    scene: Scene, ray_start: Vector, direction: Vector, distance: float
) -> str | None:
    impact = scene.ray_cast(
        bpy.context.evaluated_depsgraph_get(), ray_start, direction, distance=distance
    )
    return impact[4].name if impact[0] else None


def inspect(
    scene: Scene, camera: Object, role: int, world: World, points: f.Marks
) -> Record:
    width, height = scene.render.resolution_x, scene.render.resolution_y
    findings = {}
    direction = camera.matrix_world.to_quaternion() @ Vector((0, 0, -1))
    for key, (xyz, expected) in points.items():
        point = Vector(xyz)
        rst = world_to_camera_view(scene, camera, point)
        a, b = width * rst.x, height * (1 - rst.y)
        if min(a, width - a, b, height - b) < 3:
            raise ValueError(
                f"Image {role} {world.name} clips required {key} at {(a, b)}."
            )
        hit = initial_hit(scene, point - rst.z * direction, direction, rst.z + 0.06)
        if expected == "Orange survey bead" and hit is None:
            lateral = camera.matrix_world.to_quaternion() @ Vector((0.004, 0.013, 0))
            hit = initial_hit(
                scene, point - rst.z * direction + lateral, direction, rst.z + 0.06
            )
        if expected and hit != expected:
            raise ValueError(
                f"Image {role} {world.name} has {hit} first for {key}, expected {expected}."
            )
        if role == 3 and key == "target" and not (hit or "").startswith("Canopy seam"):
            raise ValueError("The overhead capture sees through the target roof.")
        findings[key] = {
            "xy_px": [round(a, 5), round(b, 5)],
            "hit": hit,
            "world_xyz": list(xyz),
        }
    return {
        "role": role,
        "world": world.name,
        "ortho_scale_m": camera.data.ortho_scale,
        "marks": findings,
    }


def route_audit(
    world: World, request: RenderRequest, preset: RenderPreset
) -> dict[str, str | None]:
    scene, materials = environment(request, preset)
    f.deck(materials, 3)
    f.planting(materials, request.extra_clutter)
    f.cover(world, materials)
    f.side_frame(world, 1, materials, True)
    f.side_frame(world, 2, materials, True)
    f.stations(world, materials, 5)
    f.baffle("front", world.front, materials)
    f.baffle("rear", world.rear, materials)
    f.bead(world, materials)
    bpy.context.view_layer.update()
    impact = {}
    target = Vector(world.target)
    for flag, station in zip("ABCD", world.stations, strict=True):
        start = Vector(station)
        delta = target - start
        direction = delta.normalized()
        hit = initial_hit(scene, start + 0.073 * direction, direction, delta.length)
        if flag in EXPECTED[world.name] and hit != "Orange survey bead":
            raise ValueError(f"{world.name} station {flag} hits {hit}, not the target.")
        if flag not in EXPECTED[world.name] and (
            not hit or not hit.startswith(("front ", "rear "))
        ):
            raise ValueError(
                f"{world.name} blocked station {flag} unexpectedly hits {hit}."
            )
        impact[flag] = hit
    return impact


def assembly(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    if layout != scene_layout():
        raise ValueError("The frozen hide geometry does not match the capture builder.")
    marks: f.Marks = {}

    def start(capture: Capture) -> Scene:
        nonlocal marks
        role, world = capture_state(capture.variant, capture.view.id)
        scene, marks = staged_world(role, world, request, preset)
        orthographic(capture, role, world)
        return scene

    def review(scene: Scene, camera: Object, capture: Capture) -> Record:
        role, world = capture_state(capture.variant, capture.view.id)
        return inspect(scene, camera, role, world, marks)

    def finish(_root: Path, captures: list[RenderedCapture]) -> Record:
        states = WORLDS if request.stage == "dressed" else WORLDS[:1]
        return {
            "layout": layout,
            "stage": request.stage,
            "dimensions": [preset.width, preset.height],
            "routes": {
                world.name: route_audit(world, request, preset) for world in states
            },
            "captures": [
                {
                    "variant": rec.capture.variant,
                    "view": rec.capture.view.id,
                    "path": rec.capture.relative_path.as_posix(),
                    "camera": rec.camera,
                    "sha256": rec.sha256,
                    "findings": rec.findings,
                }
                for rec in captures
            ],
        }

    return CaptureSession(start, inspect_capture=review, finish_pool=finish)
