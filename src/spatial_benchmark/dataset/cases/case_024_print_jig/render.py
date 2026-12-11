"""Photograph isolated subassemblies while auditing the physical witnesses."""

from math import cos, pi, sin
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
from spatial_benchmark.dataset.cases.case_024_print_jig import hardware as h
from spatial_benchmark.dataset.cases.case_024_print_jig.layout import (
    ANCHORS,
    CAMERA_HEIGHT,
    CAMERA_WINDOW,
    CRANK_OFFSET,
    EXPECTED,
    INPUT_X,
    MODULE,
    PAD_TOP,
    PIN_RADIUS,
    SLOT_RADIUS,
    WORLDS,
    World,
    geometry,
    role_world,
    validate_world,
)


def build(
    world: World, role: int, request: RenderRequest, preset: RenderPreset
) -> tuple[Scene, list[str]]:
    scene = g.scene()
    _, _, shape = CAMERA_WINDOW[role]
    scene.render.threads = preset.threads
    scene.render.resolution_x, scene.render.resolution_y = shape
    for field in scene.render.bl_rna.properties:
        if field.identifier.startswith("use_stamp_"):
            setattr(scene.render, field.identifier, False)
    scene.render.image_settings.color_mode = "RGB"
    scene.cycles.samples = request.samples or preset.samples
    scene.cycles.max_bounces = 0
    scene.cycles.use_denoising = False
    realistic = request.stage != "prototype"
    mats = h.materials(realistic)
    h.block(
        "Continuous maple press bench",
        ((-627, 1057), (-498, 522), (-93, 0)),
        mats["warm wood"],
        14,
    )
    h.block(
        "Bench apron", ((-608, 1029), (-515, -486), (-289, -50)), mats["cabinet"], 10
    )
    if role == 1:
        h.drive_crank(world, mats)
    elif role == 2:
        h.drivetrain(world, mats)
    else:
        h.platen(world, mats, arm=role == 3)
    clutter = h.prop_set(role, realistic, request.extra_clutter, mats)
    lamps = ((1.87, (0.06, -0.06, 0.02)), (0.65, (0.67, 0.12, -0.32)))
    for energy, orientation in lamps:
        bpy.ops.object.light_add(type="SUN")
        light = bpy.context.object
        light.rotation_euler = orientation
        light.data.energy = energy
        light.data.angle = 0
    return scene, clutter


def hit(scene: Scene, x: float, y: float, top: float = CAMERA_HEIGHT) -> str:
    found, _, _, _, obj, _ = scene.ray_cast(
        bpy.context.evaluated_depsgraph_get(),
        Vector(h.mm((x, y, top))),
        Vector((0.0, 0.0, -1.0)),
    )
    return obj.name if found else ""


def ray_prefix(
    scene: Scene, x: float, y: float, name: str, top: float = CAMERA_HEIGHT
) -> None:
    visible = hit(scene, x, y, top)
    if not visible.startswith(name):
        raise ValueError(f"Expected {name!r} at ({x:.1f}, {y:.1f}), saw {visible!r}.")


def crank_checks(scene: Scene, world: World) -> Record:
    ray_prefix(scene, INPUT_X, 0, "Crank spindle")
    ray_prefix(scene, INPUT_X + SLOT_RADIUS, 0, "Grip cap")
    sign = 1 if world.slot_ccw else -1
    inside = 92 + CRANK_OFFSET
    for degrees in range(11, 90, 2):
        angle = degrees * pi / 180
        for radius in (SLOT_RADIUS - 9, SLOT_RADIUS, SLOT_RADIUS + 9):
            x = INPUT_X + radius * cos(angle)
            y = sign * radius * sin(angle)
            ray_prefix(scene, x, y, "Crank slot well", inside)
    ray_prefix(
        scene,
        INPUT_X - PIN_RADIUS + 0.75,
        sign * SLOT_RADIUS,
        "Crank slot well",
        inside,
    )
    ray_prefix(
        scene, INPUT_X - PIN_RADIUS - 0.75, sign * SLOT_RADIUS, "Machined cover", inside
    )
    ray_prefix(
        scene,
        INPUT_X + SLOT_RADIUS + 9,
        sign * (-PIN_RADIUS + 0.75),
        "Crank slot well",
        inside,
    )
    ray_prefix(
        scene,
        INPUT_X + SLOT_RADIUS + 9,
        sign * (-PIN_RADIUS - 0.75),
        "Machined cover",
        inside,
    )
    ray_prefix(scene, INPUT_X + 72, -sign * 75, "Machined cover", inside)
    return {
        "slot_open_only_on_shown_side": True,
        "precise_tangent_wall_at_both_stops": True,
        "visible_start_and_shaft": True,
    }


def gear_checks(scene: Scene, world: World) -> Record:
    counts = []
    for index, (center, count) in enumerate(
        zip(world.gear_centers(), world.teeth, strict=True)
    ):
        ray_prefix(scene, center, 0, "Clamping spindle")
        radius = MODULE * count / 2 - 15
        ray_prefix(scene, center, radius, f"Drive gear {index + 1}")
        ray_prefix(scene, center, -radius, f"Drive gear {index + 1}")
        counts.append(count)
    return {
        "exposed_coplanar_tooth_profiles": counts,
        "shaft_centers_mm": list(world.gear_centers()),
        "planes_share_height": True,
    }


def platen_checks(scene: Scene, role: int, world: World) -> Record:
    for mark, name in zip(
        ANCHORS, ("Fixed brass hex", "Fixed steel screw"), strict=True
    ):
        x, y = mark
        for offset in (-11, 11):
            ray_prefix(scene, x + offset, y - 5, name)
    if role == 3:
        tip_x, tip_y = map(float, world.initial_tip())
        ray_prefix(scene, 0, 0, "Press pivot cap")
        for dx, dy in ((21, 0), (-21, 0), (0, 21), (0, -21)):
            ray_prefix(scene, tip_x + dx, tip_y + dy, "Stamp face")
        if any(o.name.startswith("Pad ") for o in scene.objects):
            raise ValueError("A pad enters the bare-platen image.")
    else:
        for pad in world.pads:
            x0, x1, y0, y1 = pad.edges()
            for x in (x0 + 4, x1 - 4):
                for y in (y0 + 4, y1 - 4):
                    ray_prefix(scene, x, y, f"Pad {pad.label}", PAD_TOP + 1)
        if any(o.name.startswith("Raised stamping arm") for o in scene.objects):
            raise ValueError("The arm occludes the fitted pad boundaries.")
    return {
        "shared_fixed_marks_exposed": True,
        "full_source_envelope_exposed": True,
        "arm_removed_for_plate": role == 4,
    }


def workshop(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    if layout != geometry():
        raise ValueError("The jig layout differs from its frozen setup.")
    scene: Scene
    clutter: list[str] = []
    last_key = None

    def prepare(capture: Capture) -> Scene:
        nonlocal scene, clutter, last_key
        role, world = role_world(capture.variant, capture.view.id)
        state = (world.slot_ccw, world.teeth, world.initial_tip(), world.pads)[role - 1]
        key = role, state
        if last_key != key:
            scene, clutter = build(world, role, request, preset)
            last_key = key
        return scene

    def inspect(scene: Scene, camera: Object, capture: Capture) -> Record:
        role, world = role_world(capture.variant, capture.view.id)
        center, span, shape = CAMERA_WINDOW[role]
        camera.data.type = "ORTHO"
        camera.data.ortho_scale = span / 1000
        camera.rotation_euler = (0, 0, pi if role == 4 else 0)
        bpy.context.view_layer.update()
        if role == 1:
            checks = crank_checks(scene, world)
        elif role == 2:
            checks = gear_checks(scene, world)
        else:
            checks = platen_checks(scene, role, world)
        return checks | {
            "view_role": role,
            "world": world.name,
            "camera_window": [list(center), span, list(shape)],
            "above_bench": True,
            "rolled_180_degrees": role == 4,
            "clutter": clutter,
        }

    def finish(_root: Path, rendered: list[RenderedCapture]) -> Record:
        selected = {
            role_world(row.capture.variant, row.capture.view.id)[1] for row in rendered
        }
        return {
            "stage": request.stage,
            "layout": layout,
            "answers": {
                item.name: EXPECTED[item.name] for item in WORLDS if item in selected
            },
            "nominal_clearances_mm": {
                item.name: validate_world(item) for item in WORLDS if item in selected
            },
            "captures": [
                {
                    "variant": row.capture.variant,
                    "view": row.capture.view.id,
                    "path": row.capture.relative_path.as_posix(),
                    "sha256": row.sha256,
                    "camera": row.camera,
                    "findings": row.findings,
                }
                for row in rendered
            ],
        }

    return CaptureSession(prepare, inspect_capture=inspect, finish_pool=finish)
