"""Native camera pools and physical fixtures behind the three observation roles."""

from math import pi
from pathlib import Path

import bpy
from bpy.types import Object, Scene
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
from spatial_benchmark.dataset.cases.archives.archived_case_004_board_guide import (
    fixtures as f,
)
from spatial_benchmark.dataset.cases.archives.archived_case_004_board_guide.layout import (
    DIMPLE_X,
    EXPECTED,
    FILMS,
    GROOVES,
    GUIDE_Z,
    PIN,
    SLAB,
    World,
    at_face,
    geometry,
    role_world,
    validate_world,
)


def build(
    world: World, role: int, request: RenderRequest, preset: RenderPreset
) -> tuple[Scene, list[str]]:
    scene = g.scene()
    scene.render.threads = preset.threads
    for field in scene.render.bl_rna.properties:
        if field.identifier.startswith("use_stamp_"):
            setattr(scene.render, field.identifier, False)
    scene.cycles.samples = request.samples or preset.samples
    scene.cycles.max_bounces = 0
    scene.cycles.use_denoising = False
    materials = {
        name: g.material(name, color, shader="diffuse")
        for name, color in f.PALETTE.items()
    }
    f.counter_support(materials)
    if role == 3:
        f.guide(world, materials)
    else:
        f.board_solids(world, materials)
    clutter = f.decor(materials, request.extra_clutter, role == 3)

    lamps = (
        ((2.1, (0.0, 0.0, 0.0)), (0.32, (0.25, -0.20, 0.0)))
        if role == 3
        else ((2.0, (0.65, -0.28, -0.36)), (1.0, (1.25, 0.16, 0.35)))
    )
    for energy, rotation in lamps:
        bpy.ops.object.light_add(type="SUN")
        light = bpy.context.object
        light.rotation_euler = rotation
        light.data.energy = energy
        light.data.angle = 0
    return scene, clutter


def hit(scene: Scene, xyz: tuple[float, ...], ray: tuple[int, int, int]) -> str:
    found, _, _, _, obj, _ = scene.ray_cast(
        bpy.context.evaluated_depsgraph_get(), Vector(f.mm(xyz)), Vector(ray)
    )
    return obj.name if found else ""


def front_readout(scene: Scene, camera: Object, role: int, world: World) -> Record:
    short = "teal" if role == 1 else "beech"
    absent = "beech" if role == 1 else "teal"
    short_front = world.front_to_back.index(short) < world.front_to_back.index("walnut")
    winner = short if short_front else "walnut"
    overlap = (-372, 441) if role == 1 else (360, 449)
    exposed = (-528, 415) if role == 1 else (530, 415)
    above = (overlap[0], 512)
    probes = {"overlap": overlap, "short_exposed": exposed, "walnut_exposed": above}
    for name, expect in (
        ("overlap", winner),
        ("short_exposed", short),
        ("walnut_exposed", "walnut"),
    ):
        x, z = probes[name]
        for dx in (-8, 0, 8):
            for dz in (-8, 0, 8):
                if not hit(scene, (x + dx, -3000, z + dz), (0, 1, 0)).startswith(
                    expect
                ):
                    raise ValueError(
                        f"Role {role} cannot see {expect} throughout {name}."
                    )
    group = [obj for obj in scene.objects if obj.name.startswith(absent)]
    xs = [
        world_to_camera_view(scene, camera, obj.matrix_world @ Vector(corner)).x
        for obj in group
        for corner in obj.bound_box
    ]
    guard = min(xs) - 1 if role == 1 else -max(xs)
    if guard < 0.10:
        raise ValueError(f"Excluded {absent} not wholly outside role {role}: {guard}")
    for x in (-87, 97):
        if not hit(scene, (x, -3000, 248), (0, 1, 0)).startswith("Fixed front screw"):
            raise ValueError("The fixed lip registration marks are obscured.")
    return {
        "sample_mm": probes,
        "front_board": winner,
        "excluded_board_minimum_px": guard * scene.render.resolution_x,
        "customer_lip_washers_visible": True,
    }


def plan_readout(scene: Scene, world: World) -> Record:
    for x, y, name in [
        (*PIN, "Large fixed brass pin"),
        *((DIMPLE_X, y, f"Brass dimple {i}") for i, y in enumerate(GROOVES, 1)),
    ]:
        if not hit(scene, (x, y, 3500), (0, 0, -1)).startswith(name):
            raise ValueError(f"Overhead source mark {name} is not exposed.")
    opening_probes = {}
    for letter, (lo, hi) in world.openings().items():
        cy = (lo + hi) / 2
        rays = [
            hit(scene, (x, y, 3500), (0, 0, -1))
            for x in (SLAB[0] + 3, SLAB[1] - 3)
            for y in (lo + 4, cy, hi - 4)
        ]
        if rays != ["Guide lower rail"] * 6:
            raise ValueError(f"Opening {letter} must reach the rail at both faces.")
        opening_probes[letter] = rays
    if any(
        not hit(scene, (sum(SLAB) / 2, hi + 6, 3500), (0, 0, -1)).startswith(
            "Guide upper block"
        )
        for _, hi in world.openings().values()
    ):
        raise ValueError("An open guide channel lacks its neighboring solid rim.")
    face_from_pin = {}
    pin_to_dimple = Vector((DIMPLE_X - PIN[0], world.walnut_depth() - PIN[1], 0))
    test_z = (GUIDE_Z[0] + GUIDE_Z[1]) / 2
    found, point, _, _, obj, _ = scene.ray_cast(
        bpy.context.evaluated_depsgraph_get(),
        Vector(f.mm((*PIN, test_z))),
        pin_to_dimple.normalized(),
        distance=pin_to_dimple.length / 1000,
    )
    if found:
        raise ValueError(f"Pin–dimple trace intersects {obj.name} at {point}.")
    for x in SLAB:
        face_from_pin[str(x)] = str(at_face(x, world.walnut_depth()))
    return {
        "guide_apertures_at_both_faces": opening_probes,
        "pin_to_dimple_passage_ray_clear": True,
        "exact_crossing_y_mm": face_from_pin,
    }


def counter(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    if layout != geometry():
        raise ValueError("Configuration differs from the serving-board fixture.")
    prior = None
    scene: Scene
    clutter: list[str] = []

    def prepare(capture: Capture) -> Scene:
        nonlocal prior, scene, clutter
        role, world = role_world(capture.variant, capture.view.id)
        key = (world.name, role == 3)
        if prior != key:
            scene, clutter = build(world, role, request, preset)
            prior = key
        x, y = FILMS[role]
        px_scale = 6 if request.stage != "prototype" else 4
        scene.render.resolution_x = (x[1] - x[0]) * px_scale // 5
        scene.render.resolution_y = (y[1] - y[0]) * px_scale // 5
        return scene

    def inspect(scene: Scene, camera: Object, capture: Capture) -> Record:
        role, world = role_world(capture.variant, capture.view.id)
        x, y = FILMS[role]
        camera.data.type = "ORTHO"
        camera.data.ortho_scale = (x[1] - x[0]) / 1000
        if role == 3:
            camera.rotation_euler = (0, 0, pi)
        bpy.context.view_layer.update()
        findings = (
            plan_readout(scene, world)
            if role == 3
            else front_readout(scene, camera, role, world)
        )
        return findings | {
            "role": role,
            "state": world.name,
            "clutter": clutter,
            "projection_mm": [list(x), list(y)],
            "shape_wh": [scene.render.resolution_x, scene.render.resolution_y],
            "role_camera_projection": "x reversed"
            if role == 3
            else "customer-side frontal",
        }

    def finish(_root: Path, captures: list[RenderedCapture]) -> Record:
        worlds = {
            role_world(row.capture.variant, row.capture.view.id)[1] for row in captures
        }
        return {
            "stage": request.stage,
            "layout": layout,
            "answers": {world.name: EXPECTED[world.name] for world in worlds},
            "nominal_clearances_mm": {
                world.name: validate_world(world) for world in worlds
            },
            "lighting": "Two fixed suns and no indirect bounces. Board surfaces cast no secondary shadows, while remaining opaque to camera rays.",
            "captures": [
                {
                    "variant": row.capture.variant,
                    "view": row.capture.view.id,
                    "path": row.capture.relative_path.as_posix(),
                    "sha256": row.sha256,
                    "camera": row.camera,
                    "findings": row.findings,
                }
                for row in captures
            ],
        }

    return CaptureSession(prepare, inspect_capture=inspect, finish_pool=finish)
