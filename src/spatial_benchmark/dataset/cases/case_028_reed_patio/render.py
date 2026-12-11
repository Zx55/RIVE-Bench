"""Assemble native patio captures and continuous visibility witnesses."""

from itertools import product
from pathlib import Path

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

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
from spatial_benchmark.dataset.cases.case_028_reed_patio import fixtures as f
from spatial_benchmark.dataset.cases.case_028_reed_patio.layout import (
    BLOOM_Z,
    CORE_HALF,
    FOCAL,
    LENS,
    OPTIONS,
    PAD_CHART_CENTER,
    PAD_CHART_WIDTH,
    PAD_ROW,
    ROW,
    SCREEN,
    SIZE,
    STATES,
    TILE,
    Patio,
    Point,
    geometry,
    meters,
    role_world,
)

Scene = bpy.types.Scene
Obj = bpy.types.Object


def build(
    world: Patio, request: RenderRequest, preset: RenderPreset
) -> tuple[Scene, list[Obj]]:
    scene = g.scene()
    g.configure_render(scene, *SIZE, preset.threads, request.samples or preset.samples)
    scene.render.image_settings.color_mode = "RGB"
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.exposure = -0.11
    scene.cycles.seed = 429
    scene.cycles.diffuse_bounces = 0
    scene.cycles.glossy_bounces = 0
    scene.cycles.max_bounces = 1
    scene.cycles.use_denoising = True
    scene.world.use_nodes = True
    ambient = scene.world.node_tree.nodes.get("Background")
    ambient.inputs["Color"].default_value = (0.66, 0.78, 0.9, 1)
    ambient.inputs["Strength"].default_value = 0.65
    area((1.40, -0.60, 2.7), 2.8, 135)
    area((0.90, 1.44, 2.92), 2.5, 91)

    colors = f.palette()
    f.deck(colors)
    f.architecture(colors)
    f.screen(colors)
    f.pavers(world, colors)
    if request.extra_clutter:
        f.clutter(colors)
    flower = f.flower(world, colors)
    bpy.context.view_layer.update()
    return scene, flower


def pixel(scene: Scene, camera: Obj, point: Point) -> list[float]:
    projected = world_to_camera_view(scene, camera, Vector(meters(point)))
    return [
        round(projected.x * SIZE[0], 4),
        round((1 - projected.y) * SIZE[1], 4),
        round(projected.z / TILE, 6),
    ]


def mesh_bounds(objects: list[Obj]) -> list[Point]:
    vertices = []
    for obj in objects:
        for v in obj.data.vertices:
            p = obj.matrix_world @ v.co
            vertices.append((p.x / TILE, p.y / TILE, p.z / TILE))
    return vertices


def first_hit(scene: Scene, camera: Obj, point: Point) -> str:
    start = camera.location
    tip = Vector(meters(point))
    direction = tip - start
    hit = scene.ray_cast(
        bpy.context.evaluated_depsgraph_get(),
        start,
        direction.normalized(),
        distance=direction.length + 0.011,
    )
    return hit[4].name if hit[0] else ""


def full_field(scene: Scene, camera: Obj, layout: Record) -> float:
    corners = [pixel(scene, camera, p) for p in product(*layout["pot_prism_tiles"])]
    if min(p[2] for p in corners) <= 0:
        raise ValueError("One possible plant pose is behind the camera.")
    margin = min(min(x, SIZE[0] - x, y, SIZE[1] - y) for x, y, _ in corners)
    if margin < 288:
        raise ValueError(f"Full plant support lacks a strong field margin {margin}.")
    return margin


def exact_hidden(camera: Obj, plant: list[Obj]) -> float:
    cx, cy, cz = (t / TILE for t in camera.location)
    plane_y = 2.035
    values = []
    for x, y, z in mesh_bounds(plant):
        t = (plane_y - cy) / (y - cy)
        if not 0 < t < 1:
            raise ValueError(
                "Screen certificate assumes a point behind the screening plane."
            )
        sx, sz = cx + (x - cx) * t, cz + (z - cz) * t
        values.append(
            min(
                sx - SCREEN[0][0],
                SCREEN[0][1] - sx,
                sz - SCREEN[2][0],
                SCREEN[2][1] - sz,
            )
        )
    return round(min(values) * TILE * 1000, 5)


def obstruction_audit(scene: Scene) -> list[str]:
    """Check a box containing all rays from both lenses to the recognizable core."""
    accepted = []
    for obj in scene.objects:
        if obj.type != "MESH" or obj.name.startswith("Witness"):
            continue
        only_screen = obj.name.startswith(
            ("Opaque reed panel", "Vertical reed edge", "Reed texture")
        )
        if only_screen:
            continue
        corners = [
            tuple((obj.matrix_world @ Vector(corner)) / TILE)
            for corner in obj.bound_box
        ]
        if not any(
            max(p[i] for p in corners) < lo or min(p[i] for p in corners) > hi
            for i, (lo, hi) in enumerate(
                ((-2, 10), (-2, 4.022), (3.05, BLOOM_Z + CORE_HALF))
            )
        ):
            raise ValueError(
                f"Unexpected geometry in a recognizable core sightline envelope: {obj.name}."
            )
        accepted.append(obj.name)
    return sorted(accepted)


def front_crop(scene: Scene, camera: Obj, world: Patio) -> Record:
    positions = {
        option: pixel(scene, camera, (x / 1000, PAD_ROW, 0.065))
        for option, x in zip(OPTIONS, world.pads, strict=True)
    }
    for x, y, d in positions.values():
        if not (60 < x < SIZE[0] - 60 and 60 < y < SIZE[1] - 60 and d > 0):
            raise ValueError("The front paver crop lost a declared option.")
    viewport_top = PAD_CHART_CENTER[1] + PAD_CHART_WIDTH * SIZE[1] / SIZE[0] / 2
    if viewport_top >= SCREEN[1][0]:
        raise ValueError("Query crop must remain in front of the screen.")
    borders = {
        side: pixel(scene, camera, (x, -2.0, 0.007))[0]
        for side, x in (("teal", 0), ("rust", 8))
    }
    return {
        "pad_centers_px": positions,
        "strip_u_px": borders,
        "crop_max_y_tiles": viewport_top,
    }


def pad_frustum_guard(camera: Obj, role: int, world: Patio) -> float:
    right = camera.matrix_world.to_quaternion() @ Vector((1, 0, 0))
    forward = camera.matrix_world.to_quaternion() @ Vector((0, 0, -1))
    sign = 1 if role == 1 else -1
    points = [
        (x / 1000 + dx, y, z)
        for x in world.pads
        for dx, y, z in product(
            (-0.28, 0.28), (PAD_ROW - 0.28, PAD_ROW + 0.28), (0, 0.075)
        )
    ]
    cuts = []
    for point in points:
        displacement = Vector(meters(point)) - camera.location
        cuts.append(
            sign * displacement.dot(right)
            - SIZE[0] / (2 * FOCAL) * displacement.dot(forward)
        )
    margin = min(cuts)
    if margin < 0.25:
        raise ValueError("The paver role leaks into an oblique original.")
    return round(margin * 1000, 5)


def observation(
    scene: Scene,
    camera: Obj,
    world: Patio,
    plant: list[Obj],
    role: int,
    name: str,
    layout: Record,
) -> Record:
    context = {"role": role, "state": name, "world_answer": world.result}
    if role == 3:
        return context | front_crop(scene, camera, world)
    witnesses = [pixel(scene, camera, (float(x), ROW, 0.020)) for x in range(9)]
    edges = [pixel(scene, camera, corner)[0] for corner in product(*SCREEN)]
    expected_visible = name == f"omit_{role}" or name == f"edge_{role}"
    hidden = exact_hidden(camera, plant)
    points = [
        (
            world.pot_x / 1000 + world.stem_dx + dx,
            ROW + world.stem_dy - 0.023,
            BLOOM_Z + dz,
        )
        for dx, dz in product((-0.099, 0, 0.099), repeat=2)
    ]
    hits = [first_hit(scene, camera, p) for p in points]
    if expected_visible:
        if not all(
            hit.startswith(("Witness flower core", "Witness petal")) for hit in hits
        ):
            raise ValueError(
                f"{name} lacks a full yellow core from view {role}: {hits}."
            )
    elif hidden <= 0 or any(
        not hit.startswith(("Opaque reed panel", "Vertical reed edge", "Reed texture"))
        for hit in hits
    ):
        raise ValueError(
            f"{name} screen misses the complete hidden plant in view {role}: {hidden}, {hits}."
        )

    return context | {
        "floor_anchors_px": witnesses,
        "panel_x_px": [min(edges), max(edges)],
        "full_pot_field_margin_px": full_field(scene, camera, layout),
        "pavers_outside_mm": pad_frustum_guard(camera, role, world),
        "expected_bloom": expected_visible,
        "flower_core_samples_px": [pixel(scene, camera, p) for p in points],
        "core_first_hits": hits,
        "model_visibility_edge_margin_mm": hidden,
        "disjoint_non_screen_meshes": obstruction_audit(scene),
        "projection": "level_pinhole",
    }


def patio(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    if layout != geometry():
        raise ValueError("Case geometry has changed.")
    active = None
    scene: Scene
    plant: list[Obj] = []

    def prepare(capture: Capture) -> Scene:
        nonlocal active, scene, plant
        _, state = role_world(capture.variant, capture.view.id)
        if active != state:
            scene, plant = build(STATES[state], request, preset)
            active = state
        return scene

    def inspect(scene: Scene, camera: Obj, capture: Capture) -> Record:
        role, name = role_world(capture.variant, capture.view.id)
        if role == 3:
            camera.rotation_euler = (0, 0, 0)
            camera.data.type = "ORTHO"
            camera.data.ortho_scale = TILE * PAD_CHART_WIDTH
        else:
            camera.data.type = "PERSP"
            camera.data.sensor_fit = "HORIZONTAL"
            camera.data.sensor_width = 36
            camera.data.lens = LENS
            forward = camera.rotation_euler.to_quaternion() @ Vector((0, 0, -1))
            up = camera.rotation_euler.to_quaternion() @ Vector((0, 1, 0))
            if abs(forward.z) > 1e-6 or up.z < 0.99999:
                raise ValueError(
                    "Camera is not level or vertical marks are not aligned with image columns."
                )
        bpy.context.view_layer.update()
        return observation(scene, camera, STATES[name], plant, role, name, layout)

    def finish(_output: Path, captures: list[RenderedCapture]) -> Record:
        return {
            "stage": request.stage,
            "layout": layout,
            "photometric_policy": "One common light rig, static shadow and secondary transport geometry. The plant remains physically opaque and visible to primary rays.",
            "captures": [
                {
                    "variant": entry.capture.variant,
                    "view": entry.capture.view.id,
                    "path": entry.capture.relative_path.as_posix(),
                    "sha256": entry.sha256,
                    "findings": entry.findings,
                    "camera": entry.camera,
                }
                for entry in captures
            ],
        }

    return CaptureSession(prepare, inspect, finish_pool=finish)
