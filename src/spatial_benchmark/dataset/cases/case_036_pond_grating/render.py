"""Render physically separate camera roles and audit native mesh ray paths."""

from itertools import product
from math import sqrt
from pathlib import Path

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Matrix, Vector

from spatial_benchmark.blender import geometry as g
from spatial_benchmark.blender.objects import area
from spatial_benchmark.dataset.authoring.spec import (
    Capture,
    CaptureSession,
    Record,
    RenderedCapture,
    RenderRequest,
)
from spatial_benchmark.dataset.case import RenderPreset
from spatial_benchmark.dataset.cases.case_036_pond_grating import fixtures as f
from spatial_benchmark.dataset.cases.case_036_pond_grating.layout import (
    APERTURE_HALF_X,
    APERTURE_HALF_Y,
    BASIN_X,
    BASIN_Y,
    COSINE,
    DEPTH_SCALE,
    FORWARD,
    INDEX,
    LABEL_SCALE,
    MARKER_Y_MM,
    PLAN_SCALE,
    RAIL_SCALE,
    SINE,
    SIZE,
    SLOPE,
    SQUARE,
    STRAIGHT,
    WET_ORIGIN,
    WET_SCALE,
    WORLDS,
    Point,
    Pond,
    geometry,
    resolve,
)

Scene = bpy.types.Scene
Obj = bpy.types.Object


def configure(scene: Scene, request: RenderRequest, preset: RenderPreset) -> None:
    g.configure_render(scene, *SIZE, preset.threads, request.samples or preset.samples)
    scene.render.image_settings.color_mode = "RGB"
    scene.view_settings.view_transform = "Standard"
    scene.cycles.seed = 315
    scene.cycles.max_bounces = 3
    scene.cycles.diffuse_bounces = 0
    scene.cycles.glossy_bounces = 2
    scene.cycles.transmission_bounces = 2
    scene.cycles.use_denoising = False
    scene.world.use_nodes = True
    environment = scene.world.node_tree.nodes.get("Background")
    environment.inputs["Color"].default_value = (0.35, 0.50, 0.57, 1)
    environment.inputs["Strength"].default_value = 0.72
    area((3.0, 3.6, 2.85), 4.0, 480)
    area((3.0, -4.0, 3.70), 5.0, 240)


def build(
    world: Pond, role: int, wet: bool, request: RenderRequest, preset: RenderPreset
) -> Scene:
    scene = g.scene()
    configure(scene, request, preset)
    m = f.palette()
    f.basin(world, m, wet)
    f.spars(m)
    f.gauge(world, m)
    f.rail(world, m)
    if role == 4:
        f.grating(world, m)
    if request.extra_clutter:
        f.dress(m, role)
    bpy.context.view_layer.update()
    return scene


def camera_setup(camera: Obj, role: int) -> None:
    camera.data.type = "ORTHO"
    camera.data.ortho_scale = (
        SIZE[0] / (WET_SCALE, DEPTH_SCALE, RAIL_SCALE, PLAN_SCALE)[role - 1]
    )
    if role == 1:
        c, s = map(float, (COSINE, SINE))
        camera.rotation_euler = Matrix(((c, 0, -s), (0, 1, 0), (s, 0, c))).to_euler()
    if role in (3, 4):
        camera.rotation_euler = (0, 0, 0)
    bpy.context.view_layer.update()


def pixel(scene: Scene, camera: Obj, pos: Point) -> list[float]:
    coordinate = world_to_camera_view(scene, camera, Vector(pos))
    return [round(coordinate.x * SIZE[0], 5), round((1 - coordinate.y) * SIZE[1], 5)]


def ray(
    scene: Scene, start: Vector, direction: Vector, distance: float
) -> tuple[str, Vector, Vector]:
    found, point, normal, _, obj, _ = scene.ray_cast(
        bpy.context.evaluated_depsgraph_get(), start, direction, distance=distance
    )
    return (obj.name if found else "", point, normal)


def glass_index(scene: Scene) -> float:
    prism = scene.objects.get("Water dielectric prism")
    if prism is None:
        return 1.0
    shader = prism.data.materials[0].node_tree.nodes.get("Refraction BSDF")
    if shader is None or shader.inputs["Roughness"].default_value != 0:
        raise ValueError("Expected a flat, optically clear native dielectric surface.")
    return float(shader.inputs["IOR"].default_value)


def wet_audit(scene: Scene, camera: Obj, world: Pond, wet: bool) -> Record:
    direction = camera.matrix_world.to_quaternion() @ Vector((0, 0, -1))
    if (direction - Vector(FORWARD)).length > 1e-6:
        raise ValueError(
            "Parallel optical camera no longer faces along the signed pond axis."
        )
    index = glass_index(scene)
    if abs(index - float(INDEX if wet else 1)) >= 1e-6:
        raise ValueError("Unexpected native optical index.")
    horizontal = direction.x / index
    transmitted = Vector((horizontal, 0.0, -sqrt(1 - horizontal**2)))
    slope = SLOPE if wet else STRAIGHT
    depth = float(world.depth)
    x = float(world.disk_x - world.depth * slope)
    y = -MARKER_Y_MM / LABEL_SCALE
    corners = []
    for u, v in product((0, SIZE[0]), (0, SIZE[1])):
        entry_x = (u - WET_ORIGIN) / (WET_SCALE * float(COSINE))
        entry_y = (SIZE[1] / 2 - v) / WET_SCALE
        corners.extend(((entry_x, entry_y), (entry_x + depth * float(slope), entry_y)))
    guard = min(
        min(a - BASIN_X[0], BASIN_X[1] - a, b - BASIN_Y[0], BASIN_Y[1] - b)
        for a, b in corners
    )
    if wet and guard < 0.23:
        raise ValueError("A corner ray meets a prism side before the floor.")

    checks = []
    for dx, dy in product((-0.062, 0.0, 0.062), repeat=2):
        entry = Vector((x + dx, y + dy, 0.0))
        begin = entry - direction * 7.9
        expected_hit = Vector((float(world.disk_x) + dx, y + dy, -depth))
        if wet:
            surface, hit, normal = ray(scene, begin, direction, 7.95)
            if (
                surface != "Water dielectric prism"
                or abs(hit.z) > 0.00002
                or normal.z < 0.9999
            ):
                raise ValueError(
                    f"Native incident ray does not meet the flat water boundary: {surface}, {hit}."
                )
            name, point, _ = ray(
                scene,
                hit + transmitted * 0.001,
                transmitted,
                depth / abs(transmitted.z) + 0.01,
            )
        else:
            name, point, _ = ray(
                scene, begin, direction, 7.92 + depth / abs(direction.z)
            )
        if (
            name not in {"Inset yellow disk", "Inset disk center"}
            or (point - expected_hit).length > 0.0001
        ):
            raise ValueError(
                f"Native target ray hit {name} at {point} rather than {expected_hit}."
            )
        checks.append(
            {"floor_object": name, "pixel": pixel(scene, camera, tuple(entry))}
        )

    marks = [
        pixel(scene, camera, (u, v, 0.0))
        for u, v in product((0.0, float(SQUARE)), (-SQUARE / 2, SQUARE / 2))
    ]
    for u, v in marks + [row["pixel"] for row in checks]:
        if not (55 < u < SIZE[0] - 55 and 55 < v < SIZE[1] - 55):
            raise ValueError("The optical crop loses a required source role.")
    return {
        "surface_material_ior": index,
        "positive_two_leg_target_casts": checks,
        "camera_entry_pixel": pixel(scene, camera, (x, y, 0)),
        "visible_square_pixels": marks,
        "whole_ray_prism_side_guard_mm": round(1000 * guard, 4),
        "direction": [round(v, 7) for v in direction],
    }


def plan_audit(scene: Scene, camera: Obj, world: Pond) -> Record:
    x, y = float(world.disk_x), -MARKER_Y_MM / LABEL_SCALE
    hiding = []
    for dx, dy in product((-0.075, 0.0, 0.075), repeat=2):
        hit, _, _ = ray(scene, Vector((x + dx, y + dy, 8)), Vector((0, 0, -1)), 10)
        if not hit.startswith(
            (
                "Opaque floor survey screen",
                "Real divider between apertures",
                "Fixed carriage side member",
            )
        ):
            raise ValueError(
                f"The overhead image leaks the target or lost its privacy shield: {hit}."
            )
        hiding.append(hit)

    geometry_rows = {}
    for letter, center in zip("ABCD", world.parked_x_mm, strict=True):
        cx = center / LABEL_SCALE
        aperture = []
        for dx, dy in product((-0.262, 0.262), (-0.39, 0.39)):
            hit, _, _ = ray(scene, Vector((cx + dx, y + dy, 8)), Vector((0, 0, -1)), 9)
            if hit != "Opaque floor survey screen":
                raise ValueError(
                    f"Hatch {letter} has no physical aperture at {(dx, dy)}."
                )
            aperture.append(hit)
        geometry_rows[letter] = {
            "corner_px": [
                pixel(scene, camera, (cx + dx, y + dy, 0.16))
                for dx, dy in product(
                    (-APERTURE_HALF_X / LABEL_SCALE, APERTURE_HALF_X / LABEL_SCALE),
                    (-APERTURE_HALF_Y / LABEL_SCALE, APERTURE_HALF_Y / LABEL_SCALE),
                )
            ],
            "passed_aperture_casts": aperture,
        }
    return {"target_privacy_casts": hiding, "open_parked_hatches": geometry_rows}


def pond(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    if layout != geometry():
        raise ValueError("Frozen pond geometry changed before rendering.")

    def prepare(capture: Capture) -> Scene:
        role, name = resolve(capture.variant, capture.view.id)
        return build(
            WORLDS["base" if name == "air" else name],
            role,
            name != "air",
            request,
            preset,
        )

    def inspect(scene: Scene, camera: Obj, capture: Capture) -> Record:
        role, name = resolve(capture.variant, capture.view.id)
        world = WORLDS["base" if name == "air" else name]
        camera_setup(camera, role)
        capture_facts = {
            "role": role,
            "state": name,
            "ortho_scale_m": camera.data.ortho_scale,
        }
        if role == 1:
            return capture_facts | wet_audit(scene, camera, world, name != "air")
        if role == 4:
            return capture_facts | plan_audit(scene, camera, world)
        return capture_facts | {
            "survey_datum": "water and floor" if role == 2 else "park and service"
        }

    def finish(_output: Path, captures: list[RenderedCapture]) -> Record:
        return {
            "stage": request.stage,
            "layout": layout,
            "photometric_policy": "Native dielectric transmission with IOR 4/3 and a glare-suppressed inspection viewer. The air angle equals the nominal Brewster angle. Zero bulk attenuation approximation for clear water, common continuous illumination and stable illuminated matte floor colors. Optical control removes only the dielectric.",
            "captures": [
                {
                    "variant": c.capture.variant,
                    "view": c.capture.view.id,
                    "path": c.capture.relative_path.as_posix(),
                    "sha256": c.sha256,
                    "findings": c.findings,
                    "camera": c.camera,
                }
                for c in captures
            ],
        }

    return CaptureSession(prepare, inspect, finish_pool=finish)
