"""Render finite native shadow geometry and bind measured camera roles."""

from itertools import product
from pathlib import Path

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

from spatial_benchmark.blender import geometry as g
from spatial_benchmark.dataset.authoring.spec import (
    Capture,
    CaptureSession,
    Record,
    RenderedCapture,
    RenderRequest,
)
from spatial_benchmark.dataset.case import Point, RenderPreset
from spatial_benchmark.dataset.cases.case_038_patio_cord import fixtures as f
from spatial_benchmark.dataset.cases.case_038_patio_cord.layout import (
    ANCHORS,
    FILMS,
    HEIGHTS,
    OPTIONS,
    POST,
    SIZE,
    STATES,
    TILE,
    Courtyard,
    answer,
    geometry,
    meters,
    project,
    role_world,
)

Scene = bpy.types.Scene
Object = bpy.types.Object


def build(
    world: Courtyard, role: int, request: RenderRequest, preset: RenderPreset
) -> tuple[Scene, list[Object], list[str]]:
    scene = g.scene()
    g.configure_render(scene, *SIZE, preset.threads, request.samples or preset.samples)
    scene.render.image_settings.color_mode = "RGB"
    scene.view_settings.view_transform = "Standard"
    scene.cycles.seed = 1733
    scene.cycles.diffuse_bounces = 0
    scene.cycles.glossy_bounces = 0
    scene.cycles.max_bounces = 1
    scene.cycles.use_denoising = False
    bpy.ops.object.light_add(type="SUN", location=(5, 0, 4))
    sun = bpy.context.object
    sun.name = "Direct same-elevation sunlight"
    sx, sy = map(float, STATES["base"].shift if role == 3 else world.shift)
    sun.rotation_euler = Vector((sx, sy, -1)).to_track_quat("-Z", "Y").to_euler()
    sun.data.energy = 2.3
    sun.data.angle = 0.0

    materials = f.palette(request.stage != "prototype")
    f.paving(materials)
    clutter = f.cafe_clutter(materials) if request.extra_clutter else []
    if role == 3:
        f.numbered_tiles(world, materials)
        hardware = []
    else:
        f.calibration_post(materials)
        hardware = f.casting_hardware(world, materials)
    return scene, hardware, clutter


def pixel(scene: Scene, camera: Object, point: Point) -> list[float]:
    p = world_to_camera_view(scene, camera, Vector(meters(point)))
    return [round(p.x * SIZE[0], 5), round((1 - p.y) * SIZE[1], 5), round(p.z, 6)]


def envelope(scene: Scene, camera: Object, hardware: list[Object]) -> float:
    vertices = [
        (obj.matrix_world @ vertex.co) / TILE
        for obj in hardware
        for vertex in obj.data.vertices
    ]
    return min(pixel(scene, camera, tuple(p))[0] for p in vertices) - SIZE[0]


def hit_name(scene: Scene, origin: Vector, ray: Vector) -> str:
    result = scene.ray_cast(
        bpy.context.evaluated_depsgraph_get(), origin, ray.normalized(), distance=8.0
    )
    return result[4].name if result[0] else "open"


def caster_hits(
    scene: Scene, world: Courtyard, center: tuple[float, float], radius: float
) -> list[str]:
    backward = Vector((-float(world.shift[0]), -float(world.shift[1]), 1))
    offsets = ((0, 0), (-radius, 0), (radius, 0), (0, -radius), (0, radius))
    return [
        hit_name(
            scene, Vector(meters((center[0] + dx, center[1] + dy, 0.004))), backward
        )
        for dx, dy in offsets
    ]


def shadow_role(scene: Scene, camera: Object, world: Courtyard, role: int) -> Record:
    if role == 1:
        fields = [
            (POST, HEIGHTS[0], 0.19, ("Round calibration cap", "Upright post shaft"))
        ]
    else:
        fields = [
            (world.low, HEIGHTS[1], 0.18, ("Round low end tag",)),
            (world.high, HEIGHTS[2], 0.105, ("Triangular high end tag",)),
        ]
    records = []
    for center, height, radius, allowed in fields:
        shadow = tuple(map(float, project(center, height, world.shift)))
        names = caster_hits(scene, world, shadow, radius)
        if any(not name.startswith(allowed) for name in names):
            raise ValueError(f"Expected finite tag caster absent for {role}: {names}.")
        points = [
            pixel(scene, camera, (shadow[0] + dx, shadow[1] + dy, 0))
            for dx, dy in product((-radius, radius), repeat=2)
        ]
        if min(min(x, SIZE[0] - x, y, SIZE[1] - y) for x, y, _ in points) <= 7:
            raise ValueError("The visible shadow tag lies at the crop edge.")
        records.append(
            {"caster_hits": names, "shadow_center": pixel(scene, camera, (*shadow, 0))}
        )
    return {"tag_shadow_receipts": records}


def camera_marks(scene: Scene, camera: Object, role: int) -> list[list[float]]:
    out = [pixel(scene, camera, (x, y, 0.00003)) for x, y in ANCHORS[role]]
    if min(min(x, SIZE[0] - x, y, SIZE[1] - y) for x, y, _ in out) <= 14:
        raise ValueError("A grid calibration mark was clipped.")
    return out


def compare_receiver(scene: Scene, camera: Object, world: Courtyard) -> Record:
    if any(
        obj.name.startswith(
            ("Round calibration", "Straight decoration", "Fixed footing")
        )
        for obj in scene.objects
    ):
        raise ValueError("The cleared marker photo reveals active shadow hardware.")
    pixels = {
        letter: pixel(scene, camera, (x + 0.5, y + 0.5, 0.001))
        for letter, (x, y) in zip(OPTIONS, world.marks, strict=True)
    }
    if min(min(x, SIZE[0] - x, y, SIZE[1] - y) for x, y, _ in pixels.values()) < 60:
        raise ValueError("Visible mark centers too close to source border.")
    return {"tile_marks_px": pixels, "active_hardware_removed": True}


def patio(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    if layout != geometry():
        raise ValueError("Layout differs from frozen courtyard.")
    cached_key = None
    scene: Scene
    hardware: list[Object] = []
    clutter: list[str] = []

    def prepare(capture: Capture) -> Scene:
        nonlocal cached_key, scene, hardware, clutter
        role, name = role_world(capture.variant, capture.view.id)
        key = (name, role == 3)
        if cached_key != key:
            scene, hardware, clutter = build(STATES[name], role, request, preset)
            cached_key = key
        return scene

    def inspect(scene: Scene, camera: Object, capture: Capture) -> Record:
        role, name = role_world(capture.variant, capture.view.id)
        state = STATES[name]
        film = FILMS[role]
        camera.data.type = "ORTHO"
        camera.data.ortho_scale = SIZE[0] * TILE / film.pixels_per_tile
        if role in (2, 3):
            camera.rotation_euler = (0, 0, 0)
        bpy.context.view_layer.update()
        evidence = {
            "role": role,
            "state": name,
            "anchors_px": camera_marks(scene, camera, role),
            "clutter": clutter,
            "shadow_translation_millitiles": layout["worlds"][name]["shift_millitiles"],
        }
        if role == 3:
            return evidence | compare_receiver(scene, camera, state)
        direct = envelope(scene, camera, hardware)
        if direct < 40:
            raise ValueError(
                f"Sloped cord or brace enters source view {role} by metric guard {direct}."
            )
        return (
            evidence
            | shadow_role(scene, camera, state, role)
            | {"hardware_outside_px": direct}
        )

    def finish(_root: Path, captures: list[RenderedCapture]) -> Record:
        return {
            "stage": request.stage,
            "layout": layout,
            "answers": {key: answer(state) for key, state in STATES.items()},
            "photometric_policy": "Hard directional Blender Sun, equal elevation, uniform fill and matte raised lettering. Actual finite tags, cord and brace geometry cast the shadows.",
            "captures": [
                {
                    "variant": row.capture.variant,
                    "view": row.capture.view.id,
                    "path": str(row.capture.relative_path),
                    "sha256": row.sha256,
                    "camera": row.camera,
                    "findings": row.findings,
                }
                for row in captures
            ],
        }

    return CaptureSession(prepare, inspect_capture=inspect, finish_pool=finish)
