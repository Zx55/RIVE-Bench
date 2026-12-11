"""Capture the potting table and the physically turned stand from above."""

from math import cos, sin, tau
from pathlib import Path

import bpy
from bpy.types import Object, Scene
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

from spatial_benchmark.blender import geometry as g
from spatial_benchmark.blender.objects import cube
from spatial_benchmark.dataset.authoring.spec import (
    Capture,
    CaptureSession,
    Record,
    RenderedCapture,
    RenderRequest,
)
from spatial_benchmark.dataset.case import RenderPreset
from spatial_benchmark.dataset.cases.case_033_potting_stand import decor, fixtures
from spatial_benchmark.dataset.cases.case_033_potting_stand.layout import (
    FEET,
    FOOT_BORE_CM,
    FOOT_RADIUS_CM,
    HANGING_RING_BORE_CM,
    HANGING_RING_RADIUS_CM,
    ORTHO_WIDTH_M,
    POT_CENTERS,
    SCALE,
    WORLDS,
    Placement,
    at_height,
    geometry,
    on_table,
    role_world,
)
from spatial_benchmark.dataset.cases.case_033_potting_stand.materials import surfaces


def build(
    role: int, placement: Placement, request: RenderRequest, preset: RenderPreset
) -> tuple[Scene, list[str]]:
    scene = g.scene()
    g.configure_render(
        scene,
        preset.width,
        preset.height,
        preset.threads,
        request.samples or preset.samples,
    )
    scene.cycles.use_denoising = request.stage != "prototype"
    scene.cycles.max_bounces = 3
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.render.use_stamp = False
    mat = surfaces(request.stage != "prototype")
    decor.paving(mat)
    if role == 1:
        fixtures.tabletop(mat)
        fixtures.pots(mat)
        fixtures.impressions(placement, mat["wet"])
        clutter = decor.dress_table(mat) if request.extra_clutter else []
    else:
        cube(
            "Deck kneeling mat", (0, 0, 0.029), (1.025, 0.77, 0.038), mat["mat"], 0.006
        )
        fixtures.stand(placement, mat)
        clutter = decor.dress_mat(mat) if request.extra_clutter else []
    decor.daylight(scene)
    return scene, clutter


def surface_hit(scene: Scene, point: Vector) -> str:
    hit, _, _, _, obj, _ = scene.ray_cast(
        bpy.context.evaluated_depsgraph_get(),
        Vector((point.x, point.y, 3.3)),
        Vector((0, 0, -1)),
    )
    return obj.name if hit else ""


def guard_annulus(
    scene: Scene,
    camera: Object,
    name: str,
    x_y: tuple[float, float],
    z: float,
    radial: tuple[float, float],
) -> Record:
    obj = scene.objects[name]
    center = Vector((x_y[0], x_y[1], z))
    actual = obj.matrix_world.translation
    if (actual.xy - center.xy).length >= 0.00001:
        raise ValueError(f"{name} is not registered to its corresponding contact.")
    samples = [
        center
        + Vector(
            (
                radius * cos((i + 0.27) * tau / 24),
                radius * sin((i + 0.27) * tau / 24),
                0,
            )
        )
        for radius in radial
        for i in range(24)
    ]
    missed = [
        {"point": list(point), "hit": hit}
        for point in samples
        if (hit := surface_hit(scene, point)) != name
    ]
    if missed:
        raise ValueError(f"A physical ray misses {name}: {missed[:3]}.")
    hole = surface_hit(scene, center)
    if hole == name:
        raise ValueError(f"The bore of {name} is occluded.")
    cam_center = world_to_camera_view(scene, camera, center)
    projected = [world_to_camera_view(scene, camera, p) for p in samples]
    guard = min(min(p.x, p.y, 1 - p.x, 1 - p.y) for p in projected)
    if guard <= 0.025:
        raise ValueError(f"{name} is clipped by the observation camera.")
    return {
        "witness": name,
        "true_center_xyz_m": list(center),
        "center_film_xy_unit": [cam_center.x, cam_center.y],
        "visible_rim_samples": len(samples),
        "visible_center_bore": hole,
        "minimum_border_margin_unit": guard,
    }


def ring_rays(scene: Scene, cam: Object, role: int, spec: Placement) -> Record:
    foot_samples = ((FOOT_BORE_CM + 0.18) / 100, (FOOT_RADIUS_CM - 0.19) / 100)
    if role == 1:
        marks = []
        for i, foot in enumerate(FEET, 1):
            x, y = (v / SCALE for v in on_table(spec.rotation, foot))
            center = at_height((x, y), fixtures.TOP_Z + 0.00058)
            mark = guard_annulus(
                scene, cam, f"Wet contact {i}", center[:2], center[2], foot_samples
            )
            if not mark["visible_center_bore"].startswith("Potting table plank"):
                raise ValueError(
                    "The ring does not reveal bare tabletop in its interior."
                )
            marks.append(mark)
        pots = {}
        for key, center in POT_CENTERS.items():
            p = Vector(at_height(center, fixtures.TOP_Z + 0.14))
            r = 0.095
            rim = [
                p
                + Vector(
                    (r * cos((i + 0.27) * tau / 24), r * sin((i + 0.27) * tau / 24), 0)
                )
                for i in range(24)
            ]
            if not all(surface_hit(scene, v) == f"Pot {key}" for v in rim):
                raise ValueError(f"The visible rim is obscured at pot {key}.")
            cam_xy = world_to_camera_view(scene, cam, p)
            pots[key] = [cam_xy.x, cam_xy.y]
        return {"table_contact_rays": marks, "pot_center_film_xy": pots}

    feet = []
    for i, foot in enumerate(FEET, 1):
        c = at_height((-foot[0], foot[1]), fixtures.ROLLED_DATUM_Z)
        feet.append(
            guard_annulus(
                scene, cam, f"Hollow rubber foot {i}", c[:2], c[2], foot_samples
            )
        )
    c = at_height((-spec.clasp[0], spec.clasp[1]), fixtures.ROLLED_DATUM_Z - 0.074)
    clasp = guard_annulus(
        scene,
        cam,
        "Brass hanging ring",
        c[:2],
        c[2],
        ((HANGING_RING_BORE_CM + 0.10) / 100, (HANGING_RING_RADIUS_CM - 0.10) / 100),
    )
    return {
        "underside_contact_rays": feet,
        "hanging_ring_rays": clasp,
        "underside_x_reversal": True,
    }


def make_pool(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    if layout != geometry():
        raise ValueError("The selected geometry differs from the contact fixture.")
    last: tuple[int, str] | None = None
    scene: Scene
    clutter: list[str] = []

    def prepare(capture: Capture) -> Scene:
        nonlocal last, scene, clutter
        key = role_world(capture.variant, capture.view.id)
        if last != key:
            role, name = key
            scene, clutter = build(role, WORLDS[name], request, preset)
            last = key
        return scene

    def inspect(scene: Scene, camera: Object, capture: Capture) -> Record:
        role, name = role_world(capture.variant, capture.view.id)
        camera.data.type = "ORTHO"
        camera.data.ortho_scale = ORTHO_WIDTH_M[role]
        camera.rotation_euler = (0, 0, 0)
        bpy.context.view_layer.update()
        return ring_rays(scene, camera, role, WORLDS[name]) | {
            "role": role,
            "physical_state": name,
            "camera_axial_ortho_width_m": ORTHO_WIDTH_M[role],
            "shape_wh": [scene.render.resolution_x, scene.render.resolution_y],
            "unrelated_props": clutter,
        }

    def finish(_root: Path, captures: list[RenderedCapture]) -> Record:
        return {
            "case": "potting_stand",
            "stage": request.stage,
            "layout": layout,
            "answers": {name: spec.answer for name, spec in WORLDS.items()},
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
