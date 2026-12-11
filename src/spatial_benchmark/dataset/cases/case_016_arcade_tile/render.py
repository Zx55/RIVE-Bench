"""Capture the three fixture views and inspect their evaluated mesh witnesses."""

from math import radians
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
from spatial_benchmark.dataset.cases.case_016_arcade_tile.fixtures import (
    BENCH_Z,
    XY,
    clutter,
    detached_tile,
    disk_protectors,
    meter,
    offset,
    palette,
    paving,
    recess,
)
from spatial_benchmark.dataset.cases.case_016_arcade_tile.layout import (
    BENCH_CENTER,
    BOARD_HALF_MM,
    FILM,
    FRAME_HALF_MM,
    FRAME_MARKS,
    LETTERS,
    exact_answer,
    world_name,
)

Scene = bpy.types.Scene
Obj = bpy.types.Object


def scene_for(
    world: Record, request: RenderRequest, preset: RenderPreset
) -> tuple[Scene, list[Obj], list[Obj]]:
    scene = g.scene()
    g.configure_render(
        scene,
        preset.width,
        preset.height,
        preset.threads,
        request.samples or preset.samples,
    )
    scene.render.image_settings.color_mode = "RGB"
    scene.cycles.seed = 49
    scene.cycles.max_bounces = 3
    scene.cycles.diffuse_bounces = 2
    scene.world.use_nodes = True
    ambient = scene.world.node_tree.nodes.get("Background")
    ambient.inputs["Color"].default_value = (0.70, 0.78, 0.88, 1)
    ambient.inputs["Strength"].default_value = 0.47
    area((-1.1, -1.15, 2.9), 1.9, 610)
    area((-3.4, -1.2, 2.8), 1.65, 510)

    materials = palette(request.stage != "prototype")
    paving(world, materials)
    detached_tile(world, materials)
    cover = recess(world, materials)
    if request.extra_clutter:
        clutter(materials)
    return scene, cover, disk_protectors(world, materials)


def first_hit(scene: Scene, p: XY) -> str:
    depsgraph = bpy.context.evaluated_depsgraph_get()
    result = scene.ray_cast(depsgraph, (*p, 4.70), (0, 0, -1))
    return result[4].name if result[0] else "none"


def named_hits(scene: Scene, points: dict[str, XY]) -> dict[str, str]:
    return {key: first_hit(scene, point) for key, point in points.items()}


def pixels(scene: Scene, camera: Obj, point: XY, z: float) -> list[float]:
    uv = world_to_camera_view(scene, camera, Vector((*point, z)))
    return [
        round(uv.x * scene.render.resolution_x, 4),
        round((1 - uv.y) * scene.render.resolution_y, 4),
    ]


def cardinal(axis: str, distance: int) -> tuple[XY, XY]:
    values = (
        ((-distance, 0), (distance, 0))
        if axis == "ew"
        else ((0, -distance), (0, distance))
    )
    return meter(values[0]), meter(values[1])


def corner_pixels(
    scene: Scene, camera: Obj, half: int, z: float, center: XY = (0, 0)
) -> list[list[float]]:
    return [
        pixels(scene, camera, offset(meter(p), center), z)
        for p in ((-half, -half), (half, -half), (half, half), (-half, half))
    ]


def plate_view(scene: Scene, camera: Obj, world: Record, layout: Record) -> Record:
    ears = [offset(p, BENCH_CENTER) for p in cardinal(world["tile_axis"], 299)]
    opposite = "ns" if world["tile_axis"] == "ew" else "ew"
    blanks = [offset(p, BENCH_CENTER) for p in cardinal(opposite, 288)]
    holes = [offset(meter(h), BENCH_CENTER) for h in world["holes"]]
    arrow = [offset(meter(p), BENCH_CENTER) for p in layout["local_arrow"]]
    hits = named_hits(
        scene,
        {
            "ear_1": ears[0],
            "ear_2": ears[1],
            "blank_1": blanks[0],
            "blank_2": blanks[1],
            "bore_1": holes[0],
            "bore_2": holes[1],
            "arrow": offset((0.14, 0), BENCH_CENTER),
        },
    )
    if list(hits.values()) != ["Single solid bronze tile"] * 2 + [
        "Packing foam"
    ] * 4 + ["Actual arrow in the bronze face"]:
        raise ValueError(
            f"Detached metal and bore witnesses disagree with the physical tile: {hits}."
        )
    return {
        "hits": hits,
        "corners_px": corner_pixels(
            scene, camera, layout["plate_half_width"], BENCH_Z + 0.019, BENCH_CENTER
        ),
        "candidate_points_px": {
            **{
                f"ear_{i}": pixels(scene, camera, p, BENCH_Z + 0.019)
                for i, p in enumerate(ears, 1)
            },
            **{
                f"bore_{i}": pixels(scene, camera, p, BENCH_Z + 0.019)
                for i, p in enumerate(holes, 1)
            },
            "arrow_tail": pixels(scene, camera, arrow[0], BENCH_Z + 0.0197),
            "arrow_tip": pixels(scene, camera, arrow[1], BENCH_Z + 0.0197),
        },
    }


def preserved_marks(
    scene: Scene, camera: Obj
) -> tuple[dict[str, str], dict[str, list[float]]]:
    marks = {key: meter(p) for key, p in FRAME_MARKS.items()}
    hits = named_hits(scene, marks)
    if hits != {
        "triangle": "Single triangular brass inlay",
        "dot_1": "Pale round inlay 1",
        "dot_2": "Pale round inlay 2",
    }:
        raise ValueError(
            f"The asymmetric permanent frame marks must be visible: {hits}."
        )
    return hits, {key: pixels(scene, camera, p, 0.006) for key, p in marks.items()}


def court_markers(scene: Scene, camera: Obj, world: Record) -> dict[str, list[float]]:
    return {
        letter: pixels(scene, camera, meter(p), 0.002)
        for letter, p in zip(LETTERS, world["markers"], strict=True)
    }


def recess_view(scene: Scene, camera: Obj, world: Record, layout: Record) -> Record:
    hits, points = preserved_marks(scene, camera)
    opposite = "ns" if world["pocket_axis"] == "ew" else "ew"
    pockets = cardinal(world["pocket_axis"], 296)
    blank = cardinal(opposite, 296)
    post = meter(world["post"])
    profile = named_hits(
        scene,
        {
            "pocket_1": pockets[0],
            "pocket_2": pockets[1],
            "blank_1": blank[0],
            "blank_2": blank[1],
            "post": post,
        },
    )
    if list(profile.values()) != ["Sunken well floor"] * 2 + [
        "Stone inner mounting slab"
    ] * 2 + ["Seat locating post"]:
        raise ValueError(
            f"The uncovered mount hides or confuses the mating hardware: {profile}."
        )
    centers = court_markers(scene, camera, world)
    frame_w, frame_h = scene.render.resolution_x, scene.render.resolution_y
    radius = (layout["marker_radius"] + 12) * frame_w / (1000 * camera.data.ortho_scale)
    separation = min(
        max(-u, -v, u - frame_w, v - frame_h) - radius for u, v in centers.values()
    )
    if separation < 8:
        raise ValueError(
            "The empty-seat original must exclude the entire four colored disks."
        )
    masks = [first_hit(scene, meter(p)) for p in world["markers"]]
    if not all(hit.startswith("Neutral felt disk protector") for hit in masks):
        raise ValueError(
            "The nearby ceramic disks must be shielded during preparation."
        )
    points.update(
        {
            "post": pixels(scene, camera, post, 0.016),
            "pocket_1": pixels(scene, camera, pockets[0], -0.020),
            "pocket_2": pixels(scene, camera, pockets[1], -0.020),
        }
    )
    return {
        "hits": hits | profile,
        "corners_px": corner_pixels(scene, camera, FRAME_HALF_MM, 0.005),
        "candidate_points_px": points,
        "all_disks_outside_margin_px": round(separation, 6),
        "disk_protector_hits": masks,
    }


def court_view(scene: Scene, camera: Obj, world: Record, layout: Record) -> Record:
    hits, points = preserved_marks(scene, camera)
    concealed = (*cardinal("ew", 315), *cardinal("ns", 315), meter(world["post"]))
    obstruction = [first_hit(scene, p) for p in concealed]
    if obstruction != ["Opaque protection board"] * len(concealed):
        raise ValueError(
            f"The dust board does not conceal the full variable mounting region: {obstruction}."
        )
    cue_hits = named_hits(
        scene,
        {letter: meter(p) for letter, p in zip(LETTERS, world["markers"], strict=True)},
    )
    if cue_hits != {letter: f"Ceramic disk {letter}" for letter in LETTERS}:
        raise ValueError(f"An incidental prop hides a disk: {cue_hits}.")
    centers = court_markers(scene, camera, world)
    radius = (
        scene.render.resolution_x
        * layout["marker_radius"]
        / (1000 * camera.data.ortho_scale)
    )
    corners = corner_pixels(scene, camera, BOARD_HALF_MM, 0.049)
    return {
        "hits": hits | cue_hits,
        "corners_px": corner_pixels(scene, camera, FRAME_HALF_MM, 0.005),
        "board_corners_px": corners,
        "candidate_points_px": points | centers,
        "rim_witness_px": {
            letter: [[u - radius, v], [u + radius, v]]
            for letter, (u, v) in centers.items()
        },
        "concealed_mesh_hits": obstruction,
        "cover_plan_margin_mm": BOARD_HALF_MM - layout["pocket_tip"],
    }


def arcade(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    active: str | None = None
    scene: Scene
    cover: list[Obj]
    shields: list[Obj]

    def prepare(capture: Capture) -> Scene:
        nonlocal active, scene, cover, shields
        key = world_name(capture.variant, capture.view.id)
        if key != active:
            scene, cover, shields = scene_for(layout["worlds"][key], request, preset)
            active = key
        original = capture.view.id % 10
        for part in cover:
            part.hide_render = original != 3
            part.hide_viewport = original != 3
        for part in shields:
            part.hide_render = original != 2
            part.hide_viewport = original != 2
        scene.render.resolution_x, scene.render.resolution_y = FILM[original][3]
        return scene

    def inspect(scene: Scene, camera: Obj, capture: Capture) -> Record:
        original = capture.view.id % 10
        span, roll, _, _ = FILM[original]
        camera.data.type = "ORTHO"
        camera.data.ortho_scale = span
        camera.rotation_euler = (0, 0, radians(roll))
        bpy.context.view_layer.update()

        name = world_name(capture.variant, capture.view.id)
        world = layout["worlds"][name]
        rendered = (plate_view, recess_view, court_view)[original - 1](
            scene, camera, world, layout
        )
        return rendered | {
            "world": name,
            "original": original,
            "answer": exact_answer(world)[1],
            "projection": camera.data.type,
            "image_size": list(FILM[original][3]),
            "ortho_width_m": round(camera.data.ortho_scale, 6),
            "camera_normal": list(
                camera.matrix_world.to_quaternion() @ Vector((0, 0, -1))
            ),
        }

    def finish(_root: Path, rendered: list[RenderedCapture]) -> Record:
        return {
            "authored_layout": layout,
            "stage": request.stage,
            "extra_clutter": request.extra_clutter,
            "captures_inspected": [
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

    return CaptureSession(prepare, inspect, finish_pool=finish)
