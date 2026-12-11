"""Render native original views and certify their decisive physical traces."""

from pathlib import Path

import bpy
from bpy.types import Object, Scene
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

from . import decor, fixtures
from .layout import (
    ARM_BEND_Y,
    ARM_Z,
    BINS,
    BIN_DEPTH,
    BLADE_BOTTOM,
    BLADE_Y,
    CAMERA_WIDTH_M,
    COVER_UNDERSIDE,
    QUERY,
    RAIL_ENDS,
    RAIL_Y,
    WORLDS,
    Installation,
    at_height,
    blade,
    geometry,
    role_world,
)


def build(
    role: int,
    state: Installation,
    request: RenderRequest,
    preset: RenderPreset,
) -> tuple[Scene, list[str], Record]:
    scene = g.scene()
    g.configure_render(
        scene,
        preset.width,
        preset.height,
        preset.threads,
        request.samples or preset.samples,
    )
    scene.cycles.use_denoising = request.stage != "prototype"
    scene.cycles.max_bounces = 2
    scene.cycles.diffuse_bounces = 0
    scene.cycles.glossy_bounces = 0
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.render.use_stamp = False
    mat = fixtures.surfaces(request.stage != "prototype")
    fixtures.frame(mat)
    if role == 1:
        fixtures.bins(mat)
    fixtures.arm(state, role, mat)
    spring = fixtures.guide(state.working if role == 1 else state.service, mat)
    if role == 1:
        fixtures.guard(mat)
    clutter = decor.dress(mat) if request.extra_clutter else []
    lamp = area((0.05, 0.02, 2.8), 0.68, 170)
    lamp.data.color = (1.0, 0.93, 0.84)
    return scene, clutter, spring


def hit_name(scene: Scene, origin: Vector) -> str:
    hit, _, _, _, obj, _ = scene.ray_cast(
        bpy.context.evaluated_depsgraph_get(), origin, Vector((0, 0, -1))
    )
    return obj.name if hit else ""


def verify_probes(
    scene: Scene,
    coordinates: list[tuple[float, float]],
    accepted: tuple[str, ...],
    z: float = 3.3,
) -> int:
    for x, y in coordinates:
        first = hit_name(scene, Vector(at_height(x, y, z)))
        if first not in accepted:
            raise ValueError(
                f"Unexpected ray hit {first!r} at {(x, y, z)} instead of {accepted!r}."
            )
    return len(coordinates)


def film(scene: Scene, camera: Object, x: float, y: float) -> list[float]:
    view = world_to_camera_view(scene, camera, Vector(at_height(x, y, ARM_Z)))
    if not 0.025 < view.x < 0.975 or not 0.025 < view.y < 0.975:
        raise ValueError("A source landmark fell outside the camera contract.")
    return [view.x, view.y]


def inspect_scene(
    scene: Scene, camera: Object, role: int, state: Installation
) -> Record:
    left, right = blade(state, role)
    middle = (left + right) / 2
    shoe = state.working if role == 1 else state.service
    guide = [(x, RAIL_Y) for x in RAIL_ENDS]
    shoe_centers = [(shoe, RAIL_Y + dy) for dy in (-9, 9)]
    verify_probes(
        scene, [guide[0]], ("Square end fixed screw", "Square end fixed screw slot")
    )
    verify_probes(
        scene, [guide[1]], ("Rounded end fixed screw", "Rounded end fixed screw slot")
    )
    for n, name in enumerate(("rear", "front")):
        label = f"Moving shoe {name} screw"
        verify_probes(scene, [shoe_centers[n]], (label, label + " slot"))

    spring_witnesses = []
    for step in range(41):
        x = 140 + step * (shoe - 161) / 40
        for y in range(RAIL_Y - 15, RAIL_Y + 16, 3):
            if hit_name(scene, Vector(at_height(x, y, 3.3))) == "Steel return spring":
                spring_witnesses.append((x, y))
    if len(spring_witnesses) < 25:
        raise ValueError("The coil witnesses do not confirm an exposed return spring.")

    native = {
        "rail_screws": [film(scene, camera, *pt) for pt in guide],
        "shoe_screws": [film(scene, camera, *pt) for pt in shoe_centers],
        "spring_visible_probes": len(spring_witnesses),
    }
    edge_samples = [
        (left + (right - left) * i / 12, BLADE_Y - y)
        for i in range(1, 12)
        for y in (1, 3, 5, 9, 12, 15)
    ]
    if role == 2:
        native["blade_visible_probes"] = verify_probes(
            scene,
            edge_samples,
            (
                "Brown scraping edge",
                "Rigid scraper neck",
                "Scraper clamp",
                "Small scraper screw 0",
                "Small scraper screw 1",
                "Small scraper screw 0 slot",
                "Small scraper screw 1 slot",
            ),
        )
        native["edge_lip_visible_probes"] = verify_probes(
            scene,
            [p for p in edge_samples if p[1] >= BLADE_Y - 5],
            ("Brown scraping edge",),
        )
        native["blade_ends"] = [film(scene, camera, x, BLADE_Y) for x in (left, right)]
        return native

    hidden_positions = edge_samples + [
        (shoe + (middle - shoe) * i / 9, ARM_BEND_Y + dy)
        for i in range(10)
        for dy in (-8, 0, 8)
    ]
    native["blade_and_offset_hidden_probes"] = verify_probes(
        scene, hidden_positions, ("Opaque guard roof",)
    )
    native["clear_drop_probes"] = verify_probes(
        scene, edge_samples, (f"Bin {state.answer} floor",), BLADE_BOTTOM - 0.001
    )
    if COVER_UNDERSIDE - ARM_Z < 0.020:
        raise ValueError("No vertical clearance remains between the arm and guard.")

    mouths = {}
    for key, (x0, x1) in BINS.items():
        y0, y1 = BIN_DEPTH
        for side, probes in {
            "left": [(x0 - 2, y) for y in (222, 381, 435, 482)],
            "right": [(x1 + 2, y) for y in (222, 381, 435, 482)],
            "back": [(x, y0 - 2) for x in (x0 + 20, (x0 + x1) / 2, x1 - 20)],
            "front": [(x, y1 + 2) for x in (x0 + 20, (x0 + x1) / 2, x1 - 20)],
        }.items():
            if side == "back" and abs((x0 + x1) / 2 - shoe) < 10:
                probes.pop(1)
            verify_probes(scene, probes, (f"Bin {key} {side} rim",))
        mouths[key] = [film(scene, camera, x0, y0), film(scene, camera, x1, y1)]
    native["bin_mouths"] = mouths
    return native


def make_pool(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    if layout != geometry():
        raise ValueError(
            "The scraper camera pool must use its frozen workbench layout."
        )
    current: tuple[int, str] | None = None
    scene: Scene
    clutter: list[str] = []
    spring: Record = {}

    def prepare(capture: Capture) -> Scene:
        nonlocal current, scene, clutter, spring
        key = role_world(capture.variant, capture.view.id)
        if key != current:
            role, name = key
            scene, clutter, spring = build(role, WORLDS[name], request, preset)
            current = key
        return scene

    def inspect(scene: Scene, camera: Object, capture: Capture) -> Record:
        role, name = role_world(capture.variant, capture.view.id)
        camera.data.type = "ORTHO"
        camera.data.ortho_scale = CAMERA_WIDTH_M
        camera.rotation_euler = (0, 0, 0)
        bpy.context.view_layer.update()
        return inspect_scene(scene, camera, role, WORLDS[name]) | {
            "role": role,
            "physical_state": name,
            "spring": spring,
            "clutter_props": clutter,
            "shape_wh": [scene.render.resolution_x, scene.render.resolution_y],
            "camera_ortho_width_m": CAMERA_WIDTH_M,
        }

    def finish(_root: Path, originals: list[RenderedCapture]) -> Record:
        return {
            "case": QUERY,
            "stage": request.stage,
            "layout": layout,
            "answers": {key: state.answer for key, state in WORLDS.items()},
            "captures": [
                {
                    "variant": obj.capture.variant,
                    "view": obj.capture.view.id,
                    "path": obj.capture.relative_path.as_posix(),
                    "sha256": obj.sha256,
                    "camera": obj.camera,
                    "findings": obj.findings,
                }
                for obj in originals
            ],
        }

    return CaptureSession(prepare, inspect_capture=inspect, finish_pool=finish)
