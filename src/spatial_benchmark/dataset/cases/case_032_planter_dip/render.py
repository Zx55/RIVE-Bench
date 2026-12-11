"""Build the original camera pool and audit visible geometric witnesses."""

from pathlib import Path

import bpy
from bpy.types import Object, Scene
from mathutils import Vector

from spatial_benchmark.blender import geometry as g
from spatial_benchmark.dataset.authoring.spec import (
    Capture,
    CaptureSession,
    Record,
    RenderedCapture,
    RenderRequest,
)
from spatial_benchmark.dataset.case import RenderPreset
from spatial_benchmark.dataset.cases.case_032_planter_dip import fixtures as f
from spatial_benchmark.dataset.cases.case_032_planter_dip.layout import (
    CAMERAS,
    SHAPE,
    WINDOW,
    WORLDS,
    World,
    geometry,
    role_world,
)


def scene_for(
    role: int, world: World, request: RenderRequest, preset: RenderPreset
) -> tuple[Scene, list[str]]:
    scene = g.scene()
    scene.render.threads = preset.threads
    scene.render.resolution_x, scene.render.resolution_y = SHAPE
    scene.render.image_settings.color_mode = "RGB"
    scene.cycles.samples = request.samples or preset.samples
    scene.cycles.max_bounces = 7
    scene.cycles.transmission_bounces = 6
    scene.cycles.transparent_max_bounces = 8
    scene.cycles.diffuse_bounces = 0
    scene.cycles.glossy_bounces = 0
    scene.cycles.use_denoising = False
    realistic = request.stage != "prototype"
    mats = f.surfaces(realistic)
    if role != 4:
        f.block(
            "Common pine workshop bench",
            ((-110, 643), (-210, 518), (-38, -6)),
            mats["bench"],
        )
    if role in (1, 2, 3):
        f.tank(world, mats, bare=role == 1)
    if role in (2, 3):
        f.block(
            "Workshop wall outside the gauge crop",
            ((-220, 580), (535, 548), (-70, 590)),
            mats["apron"],
        )
        f.liquid(world, mats, after=role == 3)
        if role == 3:
            f.stone(world, mats, in_tank=True)
    elif role == 4:
        f.block(
            "Bench ledge supporting the paver",
            ((-110, 505), (-10, 360), (-96, 0)),
            mats["bench"],
        )
        f.block(
            "Matte plaster behind the stone",
            ((-110, 505), (405, 421), (-7, 355)),
            mats["apron"],
        )
        f.stone(world, mats, in_tank=False)
    elif role == 5:
        f.socket_board(world, mats)

    clutter = f.dress(role, mats, extra=request.extra_clutter) if realistic else []
    lamp_data = bpy.data.lights.new("Soft workshop key", type="AREA")
    lamp_data.energy = 48
    lamp_data.shape = "DISK"
    lamp_data.size = 1.3
    light = bpy.data.objects.new("Soft workshop key", lamp_data)
    light.location = (-0.34, -0.39, 0.94)
    light.rotation_euler = (
        (Vector((0.25, 0.14, 0.0)) - light.location).to_track_quat("-Z", "Y").to_euler()
    )
    bpy.context.collection.objects.link(light)
    return scene, clutter


def name_on_ray(scene: Scene, origin: f.Point, direction: f.Point) -> str:
    hit, _, _, _, obj, _ = scene.ray_cast(
        bpy.context.evaluated_depsgraph_get(), Vector(f.mm(origin)), Vector(direction)
    )
    return obj.name if hit else ""


def overhead(scene: Scene, x: float, y: float) -> str:
    return name_on_ray(scene, (x, y, 1000), (0, 0, -1))


def visible(scene: Scene, origin: f.Point, direction: f.Point, prefix: str) -> None:
    hit = name_on_ray(scene, origin, direction)
    if not hit.startswith(prefix):
        raise ValueError(f"Expected {prefix} on ray {origin}; saw {hit}.")


def inspect_role(scene: Scene, role: int, w: World) -> Record:
    down = (0.0, 0.0, -1.0)
    front = (0.0, 1.0, 0.0)
    if role == 1:
        for x in (1.5, w.tank_length - 1.5):
            for y in (1.5, w.tank_depth - 1.5):
                visible(scene, (x, y, 1000), down, "Rectangular steel tank floor")
        for x, y in (
            (-1.5, 95),
            (w.tank_length + 1.5, 95),
            (215, -1.5),
            (215, w.tank_depth + 1.5),
        ):
            visible(scene, (x, y, 1000), down, "Outer tank lip")
        return {"continuous_inner_edges": True, "camera_axis": "down"}
    if role in (2, 3):
        level = w.before if role == 2 else w.after
        x0, x1, _, _ = WINDOW
        for x in (x0 + 7, (x0 + x1) / 2, x1 - 7):
            visible(scene, (x, -900, level - 2.2), front, "Glazing in the front wall")
            visible(scene, (x, -0.10, level - 2.2), front, "Settled volume")
            visible(scene, (x, -0.10, level + 2.2), front, "Steel wall rear")
        if role == 3:
            stone = bpy.data.objects.get("Solid sealed footing stone")
            if (
                stone is None
                or 1000 * (stone.location.z + stone.dimensions.z / 2) >= level
            ):
                raise ValueError(
                    "The solid stone is not completely submerged in the sealed tank."
                )
        return {
            "through_flush_window": True,
            "camera_axis": "front",
            "clear_margin_mm": (w.after - w.face_height) if role == 3 else None,
        }
    if role == 4:
        for x in (2, w.face_length - 2):
            for z in (2, w.face_height - 2):
                visible(scene, (x, -999, z), front, "Solid sealed footing stone")
        for x, z in ((-2, 74), (w.face_length + 2, 74), (100, w.face_height + 2)):
            visible(scene, (x, -999, z), front, "Matte plaster")
        return {"only_perpendicular_front_face": True, "camera_axis": "front"}
    for key, x in zip("ABCD", w.pads, strict=True):
        if overhead(scene, x, 0) != f"Dark opening center {key}":
            raise ValueError(f"Socket {key} is occluded in the placement board crop.")
    visible(scene, (-2, 55, 1000), down, "Fixed squared wooden fence")
    visible(scene, (2, 55, 1000), down, "Full working footprint")
    return {"four_socket_centers_and_stop_face": True, "camera_axis": "down"}


def make_pool(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    if layout != geometry():
        raise ValueError(
            "The displacement world is inconsistent with the fixture definition."
        )
    props: list[str] = []

    def prepare(capture: Capture) -> Scene:
        nonlocal props
        role, world = role_world(capture.variant, capture.view.id)
        scene, props = scene_for(role, world, request, preset)
        return scene

    def review(scene: Scene, camera: Object, capture: Capture) -> Record:
        role, world = role_world(capture.variant, capture.view.id)
        camera.data.type = "ORTHO"
        camera.data.ortho_scale = CAMERAS[role][2] / 1000.0
        if role in (1, 5):
            camera.rotation_euler = (0, 0, 0)
        bpy.context.view_layer.update()
        return inspect_role(scene, role, world) | {
            "role": role,
            "world": world.name,
            "camera_span_mm": CAMERAS[role][2],
            "shape_wh": list(SHAPE),
            "clutter": props,
        }

    def finish(_root: Path, rows: list[RenderedCapture]) -> Record:
        return {
            "stage": request.stage,
            "layout": layout,
            "answers": {world.name: world.answer for world in WORLDS},
            "captures": [
                {
                    "variant": row.capture.variant,
                    "view": row.capture.view.id,
                    "path": row.capture.relative_path.as_posix(),
                    "camera": row.camera,
                    "findings": row.findings,
                    "sha256": row.sha256,
                }
                for row in rows
            ],
        }

    return CaptureSession(prepare, review, finish_pool=finish)
