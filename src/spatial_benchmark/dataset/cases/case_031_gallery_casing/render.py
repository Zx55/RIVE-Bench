"""Produce the gallery views and independent mesh visibility receipts."""

from pathlib import Path

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Matrix, Vector

from spatial_benchmark.blender import geometry as g
from spatial_benchmark.dataset.authoring.spec import (
    Capture,
    CaptureSession,
    Record,
    RenderedCapture,
    RenderRequest,
)
from spatial_benchmark.dataset.case import RenderPreset
from spatial_benchmark.dataset.cases.case_031_gallery_casing import fixtures as f
from spatial_benchmark.dataset.cases.case_031_gallery_casing.layout import (
    FILMS,
    TILE_M,
    WORLDS,
    Film,
    Point,
    World,
    pose,
    role_and_world,
)

Obj = bpy.types.Object
Scene = bpy.types.Scene


def lighting(scene: Scene) -> None:
    scene.world.use_nodes = True
    ambient = scene.world.node_tree.nodes.get("Background")
    ambient.inputs["Color"].default_value = (0.88, 0.91, 0.94, 1)
    ambient.inputs["Strength"].default_value = 0.65
    bpy.ops.object.light_add(type="SUN", location=(2.0, -1.0, 8.0))
    sun = bpy.context.object
    sun.name = "Uniform high gallery light"
    sun.rotation_euler = (0.36, -0.20, -0.05)
    sun.data.energy = 1.68
    sun.data.angle = 0.18


def set_camera(camera: Obj, film: Film, eye: Point, target: Point) -> Vector:
    camera.location = eye
    direction = (Vector(target) - camera.location).normalized()
    approximate = Vector((float(film.sign), 0, 0))
    right = (approximate - direction * direction.dot(approximate)).normalized()
    up = right.cross(direction)
    basis = Matrix((right, up, -direction)).transposed()
    camera.rotation_euler = basis.to_euler()
    camera.data.type = "ORTHO"
    camera.data.ortho_scale = film.width * TILE_M
    bpy.context.view_layer.update()
    return direction


def px(scene: Scene, camera: Obj, point: Point) -> list[float]:
    uv = world_to_camera_view(scene, camera, Vector(f.xyz(point)))
    return [
        round(uv.x * scene.render.resolution_x, 4),
        round((1 - uv.y) * scene.render.resolution_y, 4),
    ]


def in_frame(scene: Scene, uv: list[float], pad: float = 10.0) -> bool:
    w, h = scene.render.resolution_x, scene.render.resolution_y
    return pad < uv[0] < w - pad and pad < uv[1] < h - pad


def hit(scene: Scene, direction: Vector, p: Point) -> str:
    origin = Vector(f.xyz(p)) - direction * 14.0
    ray = scene.ray_cast(bpy.context.evaluated_depsgraph_get(), origin, direction)
    return ray[4].name if ray[0] else "none"


def inspect_meshes(
    scene: Scene, camera: Obj, direction: Vector, role: int, world: World
) -> Record:
    total, left, right = (v / 1000 for v in (world.total, world.left, world.inner_blue))
    if role == 1:
        checks = [
            ((-0.13, -0.23, 0.010), "Green floor datum"),
            ((total + 0.13, -0.23, 0.010), "Blue floor datum"),
            (((left + right) / 2, 1.9, 0.92), "Removable service lids"),
        ]
    elif role in (2, 3):
        edge = left - 0.023 if role == 2 else right + 0.023
        name = "Green end stop" if role == 2 else "Blue end stop"
        stop = 0.065 if role == 2 else total - 0.065
        checks = [
            ((stop, 1.5, 0.87), name),
            ((edge, 1.64, 0.016), "Dark masonry toe trim"),
        ]
    else:
        checks = [
            ((-0.43, 2.0, 0.010), "Brass centerline inlay"),
            *[
                ((x / 1000, y / 1000, 0.054), f"Socket {letter} center")
                for letter, (x, y) in zip("ABCD", world.sockets, strict=True)
            ],
        ]
        if in_frame(scene, px(scene, camera, (total, 2.0, 0.8)), pad=-1.0):
            raise ValueError("The axle survey reveals the far stop.")

    evidence = {}
    for point, name in checks:
        image = px(scene, camera, point)
        actual = hit(scene, direction, point)
        if not in_frame(scene, image) or actual != name:
            raise ValueError(
                f"Camera {role} lost physical witness {name} at {image}, hit {actual}."
            )
        evidence[name] = image
    return evidence


def gallery(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    scene = g.scene()
    g.configure_render(
        scene,
        preset.width,
        preset.height,
        preset.threads,
        request.samples or preset.samples,
    )
    scene.render.image_settings.color_mode = "RGB"
    scene.view_settings.exposure = -0.5
    scene.cycles.max_bounces = 2
    scene.cycles.diffuse_bounces = 0
    scene.cycles.seed = 763
    lighting(scene)
    gray = request.stage == "prototype"
    mats = f.palette(gray)
    f.room(mats, not gray, request.extra_clutter)
    rolling: list[Obj] = []
    kind: tuple[int, str] | None = None

    def prepare(capture: Capture) -> Scene:
        nonlocal kind, rolling
        role, name = role_and_world(capture.variant, capture.view.id)
        new = (role if role in (2, 3) else 1, name)
        if kind != new:
            for obj in rolling:
                bpy.data.objects.remove(obj, do_unlink=True)
            old = set(scene.objects)
            f.casing(WORLDS[name], role, mats)
            f.sockets(WORLDS[name], mats)
            rolling = [obj for obj in scene.objects if obj not in old]
            kind = new
        scene.render.resolution_x, scene.render.resolution_y = FILMS[role].pixels
        return scene

    def inspect(sc: Scene, camera: Obj, capture: Capture) -> Record:
        role, name = role_and_world(capture.variant, capture.view.id)
        world = WORLDS[name]
        film = FILMS[role]
        eye, aim = pose(role, world)
        direction = set_camera(camera, film, eye, aim)
        evidence = inspect_meshes(sc, camera, direction, role, world)
        core = sc.objects["Hidden masonry core"]
        return {
            "role": role,
            "world": name,
            "answer": world.record()["answer"],
            "native_size": list(film.pixels),
            "camera_type": camera.data.type,
            "orthographic_width_m": camera.data.ortho_scale,
            "core_center_m": list(core.location),
            "core_span_m": list(core.dimensions),
            "physical_witnesses": evidence,
        }

    def finish(output: Path, captures: list[RenderedCapture]) -> Record:
        return {
            "case_id": "gallery_casing",
            "stage": request.stage,
            "authored_layout": layout,
            "captures": [
                {
                    "view": item.capture.view.id,
                    "variant": item.capture.variant,
                    "path": item.capture.relative_path.as_posix(),
                    "sha256": item.sha256,
                    "camera": item.camera,
                    "findings": item.findings,
                }
                for item in captures
            ],
        }

    return CaptureSession(prepare, inspect_capture=inspect, finish_pool=finish)
