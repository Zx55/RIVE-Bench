"""Render native wing photographs and record camera-local mesh audits."""

from itertools import pairwise, product
from math import pi, radians, sin, cos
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
from spatial_benchmark.dataset.case import RenderPreset
from spatial_benchmark.dataset.cases.case_004_exhibition_wing import fixtures as f
from spatial_benchmark.dataset.cases.case_004_exhibition_wing.layout import (
    FOCAL,
    GLOBE_Z,
    HEIGHT,
    LENS,
    ROW_Y,
    SCREEN,
    STATES,
    TILE,
    WIDTH,
    WITNESS_HALF,
    Point,
    World,
    chart,
    connector_centers,
    geometry,
    meters,
    offset,
    role_world,
    room_camera,
)

Scene = bpy.types.Scene
Obj = bpy.types.Object


def build(
    world: World, request: RenderRequest, preset: RenderPreset
) -> tuple[Scene, list[Obj]]:
    scene = g.scene()
    g.configure_render(
        scene, WIDTH, HEIGHT, preset.threads, request.samples or preset.samples
    )
    scene.render.image_settings.color_mode = "RGB"
    scene.view_settings.view_transform = "Standard"
    scene.cycles.seed = 438
    scene.cycles.diffuse_bounces = 0
    scene.cycles.glossy_bounces = 0
    scene.cycles.max_bounces = 1
    scene.cycles.use_denoising = False
    scene.world.use_nodes = True
    ambient = scene.world.node_tree.nodes.get("Background")
    ambient.inputs["Color"].default_value = (0.82, 0.90, 1, 1)
    ambient.inputs["Strength"].default_value = 1.00
    p = f.palette()
    f.limestone_floor(p)
    f.wing_walls(world, p)
    f.bridge_fixtures(world, p, request.extra_clutter)
    f.mat_rooms(world, p, request.extra_clutter)
    lamp = f.display(world, p, request.extra_clutter)
    bpy.context.view_layer.update()
    return scene, lamp


def configure_camera(scene: Scene, camera: Obj, world: World, role: int) -> None:
    if role <= 2:
        room = room_camera(world, role)
        camera.location = meters(room.eye)
        angle = radians(room.heading)
        direction = Vector((sin(angle), cos(angle), 0))
        camera.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
        camera.data.type = "PERSP"
        camera.data.sensor_fit = "HORIZONTAL"
        camera.data.sensor_width = 36
        camera.data.lens = LENS
        scene.render.resolution_x, scene.render.resolution_y = WIDTH, HEIGHT
        if abs((camera.rotation_euler.to_quaternion() @ Vector((0, 0, -1))).z) > 1e-6:
            raise ValueError("The shelf camera is not level.")
    else:
        survey = chart(world, role)
        camera.location = meters((*survey.center, 19))
        camera.rotation_euler = (0, 0, 0 if survey.sign == 1 else pi)
        camera.data.type = "ORTHO"
        camera.data.ortho_scale = TILE * max(survey.size) / survey.pitch
        scene.render.resolution_x, scene.render.resolution_y = survey.size
    bpy.context.view_layer.update()


def pixel(scene: Scene, camera: Obj, point: Point) -> list[float]:
    hit = world_to_camera_view(scene, camera, Vector(meters(point)))
    return [
        round(hit.x * scene.render.resolution_x, 4),
        round((1 - hit.y) * scene.render.resolution_y, 4),
        round(hit.z / TILE, 6),
    ]


def ray(scene: Scene, start: Point, end: Point) -> str:
    origin = Vector(meters(start))
    worldvec = Vector(meters(end)) - origin
    result = scene.ray_cast(
        bpy.context.evaluated_depsgraph_get(),
        origin,
        worldvec.normalized(),
        distance=worldvec.length + 0.004,
    )
    return result[4].name if result[0] else ""


def bbox(obj: Obj) -> tuple[Point, ...]:
    return tuple(
        tuple(float(x) / TILE for x in obj.matrix_world @ Vector(point))
        for point in obj.bound_box
    )


def connectors(scene: Scene, world: World) -> Record:
    samples = []
    for (a, y), (b, Y) in pairwise(connector_centers(world)):
        if a == b:
            continue
        witnesses = []
        for j, dx in product(range(13), (-0.47, 0, 0.47)):
            at = y + (Y - y) * j / 12
            x = offset(world, at) + dx
            first = ray(scene, (x, at, 0.22), (x, at, -0.07))
            second = ray(scene, (x, at, 3.1), (x, at, 0.25))
            if (
                not first.startswith(
                    (
                        "Continuous ",
                        "Stone surround",
                        "Fixed inlay",
                        "Brass grid stud",
                        "Blue continuation strip",
                        "Exhibition floor strip",
                        "Fixed wing direction",
                    )
                )
                or second
            ):
                raise ValueError(
                    f"Connector obstructed at {(x, at)}: {(first, second)}"
                )
            witnesses.append([round(x, 5), round(at, 5), first])
        samples.append({"from": [a, y], "to": [b, Y], "samples": witnesses})
    return {"connected_floor_routes": samples}


def audit_shelf(
    scene: Scene,
    camera: Obj,
    world: World,
    name: str,
    role: int,
    lamps: list[Obj],
) -> Record:
    bx, by = world.positions()["blue"]
    cx, cy, cz = room_camera(world, role).eye
    points = product((-0.28, 8.28), (3.75, 4.25), (1.71, 3.29))
    full = [pixel(scene, camera, (bx + x, by + y, z)) for x, y, z in points]
    depth = max(d for _, _, d in full)
    margin = min(min(x, WIDTH - x, y, HEIGHT - y) for x, y, _ in full)
    patch = [
        2 * WITNESS_HALF * FOCAL * (by + ROW_Y - cy) / depth**2,
        2 * WITNESS_HALF * FOCAL / depth,
    ]
    if (
        margin < 300
        or min(d for _, _, d in full) <= 0
        or patch[0] < 10
        or patch[1] < 19
    ):
        raise ValueError(
            f"The recognizable globe support exceeds the visible envelope: {full} {patch}."
        )
    board = next(obj for obj in scene.objects if obj.name == "Opaque display board")
    box = tuple(bbox(board))
    a, b = min(p[0] for p in box), max(p[0] for p in box)
    e, f = min(p[2] for p in box), max(p[2] for p in box)
    plane_y = max(p[1] for p in box) - 0.002
    coverage = []
    for obj in lamps:
        for x, y, z in bbox(obj):
            t = (plane_y - cy) / (y - cy)
            sx, sz = cx + t * (x - cx), cz + t * (z - cz)
            coverage.append(min(sx - a, b - sx, sz - e, f - sz) * TILE * 1000)
    envelope = (
        (bx - 2.11, bx + 10.11),
        (by - 2.26, by + ROW_Y + 0.001),
        (GLOBE_Z - WITNESS_HALF, GLOBE_Z + WITNESS_HALF),
    )
    for obj in scene.objects:
        if obj.type != "MESH" or obj in lamps or obj.name == "Opaque display board":
            continue
        if obj.name.startswith(("Placard line", "Exhibit placard")):
            # All decoration remains inside the board's silhouette.
            if all(a < xyz[0] < b and e < xyz[2] < f for xyz in bbox(obj)):
                continue
        boundaries = [tuple(v[k] for v in bbox(obj)) for k in range(3)]
        if not any(
            max(vec) < lo or min(vec) > hi
            for vec, (lo, hi) in zip(boundaries, envelope, strict=True)
        ):
            raise ValueError(f"{obj.name} intersects the clear red-globe ray envelope.")
    samples = [
        (bx + float(world.lamp_x) + dx, by + ROW_Y, GLOBE_Z + dz)
        for dx, dz in product((-WITNESS_HALF, 0.0, WITNESS_HALF), repeat=2)
    ]
    exposed = name in (f"omit_{role}", f"edge_{role}")
    hits = [ray(scene, (cx, cy, cz), point) for point in samples]
    if exposed:
        if not all(hit.startswith("Lamp bright globe") for hit in hits):
            raise ValueError(f"Red witness is not readable in {name}/{role}: {hits}")
    elif min(coverage) <= 0 or not all(
        hit.startswith(("Opaque display board", "Exhibit placard", "Placard line"))
        for hit in hits
    ):
        raise ValueError(
            f"Part or all of the lamp leaks in {name}/{role}: {min(coverage)}, {hits}"
        )
    sts = [(bx + i, by + ROW_Y, 0.017) for i in range(9)]
    if not all(
        ray(scene, (cx, cy, cz), (x, y, z - 0.009)).startswith("Blue-gray row stud")
        for x, y, z in sts
    ):
        raise ValueError(f"A floor witness is blocked from view {role}.")
    projected_panel = [pixel(scene, camera, point)[0] for point in box]
    return {
        "red_expected": exposed,
        "full_lamp_frustum_px": round(margin, 5),
        "recognizable_patch_px": [round(x, 5) for x in patch],
        "opaque_board_actual_box": [
            [round(min(t), 5), round(max(t), 5)] for t in zip(*box, strict=True)
        ],
        "panel_u_px": [min(projected_panel), max(projected_panel)],
        "full_lamp_cover_mm": round(min(coverage), 6),
        "bright_mesh_first_hits": hits,
        "row_projections": [pixel(scene, camera, p) for p in sts],
    }


def audit_survey(scene: Scene, camera: Obj, world: World, role: int) -> Record:
    survey = chart(world, role)
    ((low_x, high_x), (low_y, high_y)) = survey.bounds()
    if role == 5:
        x, y = world.positions()["amber"]
        board_y = world.positions()["blue"][1] + SCREEN[1][0]
        if min(low_x - (x - 3 + 0.48), board_y - high_y) < 0.10:
            raise ValueError("The cropped survey exposes the second ring or the board.")
    if role in (3, 4, 5):
        here = list(world.positions().items())[role - 3 : role - 1]
        witnesses = [(f"Fixed inlay {key}", x + 0.15, y - 0.15) for key, (x, y) in here]
        if role == 4:
            x, y = world.positions()["amber"]
            witnesses.append(("Fixed inlay amber", x - 3 + 0.15, y - 0.15))
    else:
        witnesses = [
            (
                f"Observer mat {m.name}",
                float(m.x) + 0.24,
                ROOM_SHIFT_Y[role] + float(m.y),
            )
            for m in world.mats[(role - 6) * 2 : (role - 5) * 2]
        ]
    for key, x, y in witnesses:
        if not (low_x < x < high_x and low_y < y < high_y) or not ray(
            scene, (x, y, 19), (x, y, 0)
        ).startswith(key):
            raise ValueError(
                f"Survey {role} obscures the retained biometric mark {key} at {x, y}."
            )
    return {
        "crop_xy_tiles": [[low_x, high_x], [low_y, high_y]],
        "visible_mosaic_or_mat_samples": [
            [name, pixel(scene, camera, (x, y, 0.018))] for name, x, y in witnesses
        ],
        "sign": survey.sign,
    }


ROOM_SHIFT_Y = {6: -4, 7: -10}


def exhibition(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    if layout != geometry():
        raise ValueError("Changed exhibition geometry against the frozen layout.")
    name = ""
    scene: Scene
    lamps: list[Obj] = []
    routes: Record = {}

    def prepare(capture: Capture) -> Scene:
        nonlocal name, scene, lamps, routes
        _, selected = role_world(capture.variant, capture.view.id)
        if name != selected:
            scene, lamps = build(STATES[selected], request, preset)
            routes = connectors(scene, STATES[selected])
            name = selected
        return scene

    def inspect(scene: Scene, camera: Obj, capture: Capture) -> Record:
        role, key = role_world(capture.variant, capture.view.id)
        world = STATES[key]
        configure_camera(scene, camera, world, role)
        facts = (
            audit_shelf(scene, camera, world, key, role, lamps)
            if role in (1, 2)
            else audit_survey(scene, camera, world, role)
        )
        return (
            facts
            | {
                "role": role,
                "world": key,
                "answer": world.answer(),
                "camera_type": camera.data.type,
                "size": [scene.render.resolution_x, scene.render.resolution_y],
                "eye_tiles": [round(v / TILE, 6) for v in camera.location],
            }
            | routes
        )

    def finish(_path: Path, captures: list[RenderedCapture]) -> Record:
        return {
            "stage": request.stage,
            "authored_layout": layout,
            "common_lighting": "Fixed surface-normal shading with secondary light transport excluded. All camera-facing board and lamp meshes remain opaque to primary rays.",
            "captures": [
                {
                    "variant": record.capture.variant,
                    "view": record.capture.view.id,
                    "path": record.capture.relative_path.as_posix(),
                    "sha256": record.sha256,
                    "camera": record.camera,
                    "findings": record.findings,
                }
                for record in captures
            ],
        }

    return CaptureSession(prepare, inspect, finish_pool=finish)
