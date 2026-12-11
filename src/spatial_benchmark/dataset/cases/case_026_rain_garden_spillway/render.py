"""Native cameras and ray checks for the spillway."""

from collections import Counter
from itertools import product
from math import isclose, pi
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
from spatial_benchmark.dataset.case import Point as Point3
from spatial_benchmark.dataset.case import RenderPreset
from spatial_benchmark.dataset.cases.case_026_rain_garden_spillway import fixtures as f
from spatial_benchmark.dataset.cases.case_026_rain_garden_spillway.layout import (
    FILMS,
    HIGH_CORNER,
    INLAYS,
    LEVEL_FIT,
    LEVEL_Z,
    PROFILE_FIT,
    SIZE,
    TILE,
    WORLDS,
    Spillway,
    meters,
    role_world,
    scene_layout,
)

Scene = bpy.types.Scene
Object = bpy.types.Object


def build(world: Spillway, request: RenderRequest, preset: RenderPreset) -> Scene:
    scene = g.scene()
    g.configure_render(scene, *SIZE, preset.threads, request.samples or preset.samples)
    scene.render.image_settings.color_mode = "RGB"
    scene.view_settings.view_transform = "Standard"
    scene.world.color = (0.27, 0.28, 0.23)
    scene.cycles.seed = 29504
    scene.cycles.use_denoising = False
    scene.cycles.max_bounces = 1
    scene.render.image_settings.compression = 13
    f.paving(world, f.materials(), request.extra_clutter)
    return scene


def pixel(scene: Scene, camera: Object, point: Point3) -> list[float]:
    p = world_to_camera_view(scene, camera, Vector(meters(point)))
    return [round(p.x * SIZE[0], 5), round((1 - p.y) * SIZE[1], 5)]


def direct_hit(scene: Scene, camera: Object, point: Point3) -> str:
    rotation = camera.matrix_world.to_quaternion()
    direction = rotation @ Vector((0, 0, -1))
    origin = Vector(meters(point)) - 8 * direction
    result = scene.ray_cast(
        bpy.context.evaluated_depsgraph_get(), origin, direction, distance=12
    )
    return result[4].name if result[0] else "open"


def named_target(
    scene: Scene, camera: Object, point: Point3, name: str, minimum: int = 8
) -> Record:
    captured = direct_hit(scene, camera, point)
    if captured != name:
        raise ValueError(f"Blocked {name!r} at {point}, first object was {captured!r}.")
    px = pixel(scene, camera, point)
    if min(px[0], SIZE[0] - px[0], px[1], SIZE[1] - px[1]) < minimum:
        raise ValueError(f"Clipped camera cue {name!r} at {px}.")
    return {"target": captured, "center_px": px}


def plane_receipt(scene: Scene, world: Spillway) -> Record:
    mesh = scene.objects["Single uninterrupted drainage plane"].data
    points = [vertex.co / TILE for vertex in mesh.vertices]
    residual = max(abs(p.z - float(world.height(p.x, p.y))) for p in points)
    if residual > 1e-5:
        raise ValueError("Nonplanar stone face within the apron.")

    edge_count: Counter[tuple[int, int]] = Counter()
    area = 0.0
    for face in mesh.polygons:
        corners = list(face.vertices)
        if len(corners) != 4:
            raise ValueError("The apron tessellation changed.")
        for i, j in zip(corners, corners[1:] + corners[:1], strict=True):
            edge_count[tuple(sorted((i, j)))] += 1
            a, b = points[i], points[j]
            area += (a.x * b.y - b.x * a.y) / 2

    for (i, j), frequency in edge_count.items():
        a, b = points[i], points[j]
        boundary = any(
            isclose(a[axis], value, abs_tol=1e-6)
            and isclose(b[axis], value, abs_tol=1e-6)
            for axis, value in ((0, 0), (0, 8), (1, 0), (1, 6))
        )
        if (frequency, boundary) not in ((1, True), (2, False)):
            raise ValueError("Unexpected seam or hole in the paved face.")
    if abs(area - 48) > 1e-4:
        raise ValueError("The paved face does not fill the uninterrupted apron.")
    return {
        "connected_quads": len(mesh.polygons),
        "nominal_plan_area_tiles": round(area, 4),
        "max_plane_residual_mm": residual * TILE * 1000,
    }


def profile(scene: Scene, camera: Object, role: int, world: Spillway) -> Record:
    def point(run: float, z: float, depth: float) -> Point3:
        return (run, depth, z) if role == 1 else (depth, run, z)

    marks = []
    levels = []
    grade = world.fall_x if role == 1 else world.fall_y
    for index, run in enumerate(PROFILE_FIT[role]):
        at = point(run, float(HIGH_CORNER - grade * run), -0.049)
        marks.append(named_target(scene, camera, at, f"Apron witness {role}-{index}"))
    for index, run in enumerate(LEVEL_FIT[role]):
        at = point(run, LEVEL_Z[role], -0.088)
        levels.append(named_target(scene, camera, at, f"Level witness {role}-{index}"))
    return {"surface_receipts": marks, "level_receipts": levels, "equal_scale": True}


def overhead(scene: Scene, camera: Object, role: int, world: Spillway) -> Record:
    anchors = [
        named_target(
            scene,
            camera,
            (x, y, float(world.height(x, y)) + 0.004),
            f"Flush chart inlay {name}",
        )
        for name, (x, y) in zip(f.ANCHOR_NAMES, INLAYS, strict=True)
    ]
    x, y = map(float, world.start)
    px = pixel(scene, camera, (x, y, float(world.height(x, y))))
    plan = {"inlay_receipts": anchors, "center_row_px": px[1]}
    if role == 3:
        curb = pixel(scene, camera, (4, 6, float(world.height(4, 6))))
        if curb[1] >= -0.15 * SIZE[1]:
            raise ValueError("Curb is near the starting-marker crop.")
        return plan | {
            "start_receipt": named_target(
                scene,
                camera,
                (x, y, float(world.height(x, y)) + 0.006),
                "Brass starting disk",
            ),
            "outside_curb_px": -curb[1],
        }
    if px[1] >= -0.12 * SIZE[1]:
        raise ValueError("Start is near the reversed curb crop.")

    openings = {}
    for mouth in world.mouths:
        lo, hi = map(float, mouth.edges)
        mid = (lo + hi) / 2
        inside = [
            named_target(
                scene,
                camera,
                (x, y, float(world.height(x, y)) - 0.33),
                f"Channel {mouth.letter} below curb",
            )
            for x, y in product((lo + 0.04, mid, hi - 0.04), (6.05, 6.35))
        ]
        lip = [
            direct_hit(scene, camera, (x, 6.03, float(world.height(x, 6.03))))
            for x in (lo - 0.027, hi + 0.027)
        ]
        if any(
            not name.startswith(("Blue masonry", "Last blue curb pier")) for name in lip
        ):
            raise ValueError(f"Missing physical jambs for {mouth.letter}: {lip}.")
        openings[mouth.letter] = {"channel_receipts": inside, "jambs": lip}

    return plan | {
        "outside_start_px": -px[1],
        "sole_apron_curb_y_tiles": 6,
        "openings": openings,
    }


def spillway(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    if layout != scene_layout():
        raise ValueError("The spillway scene layout changed.")
    key = ""
    scene: Scene
    plane: Record = {}

    def prepare(capture: Capture) -> Scene:
        nonlocal key, plane, scene
        _, state = role_world(capture.variant, capture.view.id)
        if state != key:
            scene = build(WORLDS[state], request, preset)
            plane = plane_receipt(scene, WORLDS[state])
            key = state
        return scene

    def inspect(scene: Scene, camera: Object, capture: Capture) -> Record:
        seq, state = role_world(capture.variant, capture.view.id)
        world = WORLDS[state]
        camera.data.type = "ORTHO"
        camera.data.ortho_scale = SIZE[0] * TILE / FILMS[seq].pitch_px
        if seq > 2:
            camera.rotation_euler = (0, 0, pi if seq == 4 else 0)
        bpy.context.view_layer.update()
        details = (
            profile(scene, camera, seq, world)
            if seq < 3
            else overhead(scene, camera, seq, world)
        )
        return {
            "plane": plane,
            "state": state,
            "role": seq,
            "axis_role": ["+x", "+y", "plan", "rolled 180°"][seq - 1],
        } | details

    def finish(_root: Path, rows: list[RenderedCapture]) -> Record:
        return {
            "stage": request.stage,
            "layout": layout,
            "answers": {state: world.answer() for state, world in WORLDS.items()},
            "photometric_policy": "Diffuse-look stone survey visualization with an orientation-neutral baked surface color, native physical marks and opaque jambs, and no cast shadow cue. All captures use the same mesh pipeline.",
            "captures": [
                {
                    "variant": row.capture.variant,
                    "view": row.capture.view.id,
                    "path": str(row.capture.relative_path),
                    "sha256": row.sha256,
                    "camera": row.camera,
                    "findings": row.findings,
                }
                for row in rows
            ],
        }

    return CaptureSession(prepare, inspect_capture=inspect, finish_pool=finish)
