"""Render four survey cameras and inspect the actual dressed garden meshes."""

from itertools import product
from pathlib import Path
from typing import Any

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
from spatial_benchmark.dataset.cases.case_027_garden_camera_survey import fixtures as f
from spatial_benchmark.dataset.cases.case_027_garden_camera_survey.layout import (
    FILM_WIDTH,
    OVERHEAD_SIZE,
    RIM_Z,
    SIGHT_Z,
    SIZE,
    WALL_FACES,
    crossing,
    point_mm,
    role_for,
    world_name,
)

Obj = bpy.types.Object
Scene = bpy.types.Scene
XYZ = tuple[int, int, int]


def scene_for(
    world: Record, request: RenderRequest, preset: RenderPreset
) -> tuple[Scene, list[Obj], list[Obj], list[Obj]]:
    scene = g.scene()
    g.configure_render(
        scene,
        preset.width,
        preset.height,
        preset.threads,
        request.samples or preset.samples,
    )
    scene.view_settings.exposure = -0.85
    scene.render.image_settings.color_mode = "RGB"
    scene.cycles.seed = 20
    scene.cycles.max_bounces = 2
    scene.cycles.diffuse_bounces = 0
    scene.world.use_nodes = True
    background = scene.world.node_tree.nodes.get("Background")
    background.inputs["Color"].default_value = (0.92, 0.96, 1.0, 1)
    background.inputs["Strength"].default_value = 0.67
    bpy.ops.object.light_add(type="SUN", rotation=(0.40, -0.52, 0.0))
    sun = bpy.context.object
    sun.name = "Fixed diffuse garden daylight"
    sun.data.energy = 1.55
    sun.data.angle = 0.37
    for direction in ((0, 1, -0.24), (-1, 0, -0.24)):
        orientation = Vector(direction).to_track_quat("-Z", "Y").to_euler()
        bpy.ops.object.light_add(type="SUN", rotation=orientation)
        fill = bpy.context.object
        fill.name = "Constant-direction survey fill"
        fill.data.energy = 0.64
        fill.data.angle = 0.20
    overhead_fill = area((4.5, 3.5, 32.0), 13.0, 200)
    overhead_fill.name = "Subtle floor bounce"

    detailed = request.stage != "prototype"
    mat = f.palette(not detailed)
    f.paving(mat)
    f.mount_datums(mat)
    f.fixed_garden(mat, detailed)
    covers, plugs = f.windbreaks(mat, detailed)
    for cover in (*covers, *plugs):
        cover.visible_shadow = False
    clippable_trellis = f.trellis(world, mat, detailed)
    f.bed(world, mat, detailed)
    f.mounts(world, mat)
    if request.extra_clutter:
        f.clutter(mat)
    return scene, covers, plugs, clippable_trellis


def show(parts: list[Obj], visible: bool) -> None:
    for part in parts:
        part.hide_viewport = not visible
        part.hide_render = not visible


def camera_normal(camera: Obj) -> Vector:
    return camera.matrix_world.to_quaternion() @ Vector((0, 0, -1))


def camera_pixels(scene: Scene, camera: Obj, pts: list[XYZ]) -> list[list[float]]:
    projected = []
    for point in pts:
        uv = world_to_camera_view(scene, camera, Vector(point_mm(point)))
        projected.append(
            [
                round(uv.x * scene.render.resolution_x, 4),
                round((1 - uv.y) * scene.render.resolution_y, 4),
                round(uv.z, 5),
            ]
        )
    return projected


def in_frame(scene: Scene, px: list[float], inset: int = 0) -> bool:
    u, v, d = px
    return (
        inset < u < scene.render.resolution_x - inset
        and inset < v < scene.render.resolution_y - inset
        and d > 0.0
    )


def feature(
    scene: Scene, camera: Obj, pts: list[XYZ], inset: int = 7
) -> list[list[float]]:
    projected = camera_pixels(scene, camera, pts)
    if not all(in_frame(scene, px, inset) for px in projected):
        raise ValueError(
            f"Required evidence clipped or behind the camera: {projected}."
        )
    return projected


def first_hit(scene: Scene, origin: Vector, target: Vector, tolerance: float) -> str:
    diff = target - origin
    hit, _, _, _, obj, _ = scene.ray_cast(
        bpy.context.evaluated_depsgraph_get(),
        origin,
        diff.normalized(),
        distance=diff.length + tolerance,
    )
    return obj.name if hit else ""


def photo_hit(scene: Scene, camera: Obj, p: XYZ) -> str:
    target = Vector(point_mm(p))
    forward = camera_normal(camera).normalized()
    depth = (target - camera.location).dot(forward)
    if depth <= 0.01:
        return "behind camera"
    origin = target - (depth - 0.01) * forward
    return first_hit(scene, origin, target, 0.0007)


def bed_samples(world: Record) -> list[XYZ]:
    x0, x1 = world["east"]
    y0, y1 = world["north"]
    z = RIM_Z - 25
    return [
        (x, y, z)
        for x, y in product(
            (x0 + 5, (x0 + x1) // 2, x1 - 5),
            (y0 + 5, (y0 + y1) // 2, y1 - 5),
        )
        if x in (x0 + 5, x1 - 5) or y in (y0 + 5, y1 - 5)
    ]


def witnessed_bed(scene: Scene, camera: Obj, world: Record, role: int) -> Record:
    x0, x1 = world["east"]
    y0, y1 = world["north"]
    z = RIM_Z - 32
    if role == 1:
        edges = [(x0, y0, z), (x1, y0, z)]
        on_mesh = [(x0 + 5, y0, z), (x1 - 5, y0, z)]
        tags = [(x, f.SOUTH_HATCH[1] - 10, f.PROFILE_TAG_Z) for x in f.PROFILE_TAG_X]
    else:
        edges = [(x1, y0, z), (x1, y1, z)]
        on_mesh = [(x1, y0 + 5, z), (x1, y1 - 5, z)]
        tags = [(f.EAST_HATCH[1] + 10, y, f.PROFILE_TAG_Z) for y in f.PROFILE_TAG_Y]

    hits = [photo_hit(scene, camera, p) for p in on_mesh]
    if not all(name.startswith("Terracotta rim") for name in hits):
        raise ValueError(
            f"Photographed hatch does not admit both rim endpoints: {hits}."
        )
    return {
        "rim_edges_px": feature(scene, camera, edges),
        "rim_endpoint_first_hits": hits,
        "survey_anchors_px": feature(scene, camera, tags),
    }


def witnessed_mounts(scene: Scene, camera: Obj, world: Record) -> Record:
    points = [(x, y, f.GOLD_TOP) for x, y in world["cameras"]]
    hits = [photo_hit(scene, camera, p) for p in points]
    if hits != [f"Gold mount center {letter}" for letter in "ABCD"]:
        raise ValueError(f"Gold cap centers are obscured or mislabeled: {hits}.")
    projections = camera_pixels(scene, camera, bed_samples(world))
    if any(in_frame(scene, px) for px in projections):
        raise ValueError("Exterior survey reveals unsupported target footprint.")
    return {
        "mount_centers_px": feature(scene, camera, points, 35),
        "mount_first_hits": hits,
        "x_anchors_px": feature(
            scene, camera, [(x, f.MOUNT_TAG_Y, f.TILE_TAG_Z) for x in f.PROFILE_TAG_X]
        ),
        "y_anchors_px": feature(
            scene,
            camera,
            [(f.MOUNT_TAG_X, y, f.TILE_TAG_Z) for y in range(-5000, 0, 1000)],
        ),
        "fence_front_center_row_px": camera_pixels(
            scene, camera, [(1000, WALL_FACES[0], SIGHT_Z)]
        )[0],
    }


def witnessed_openings(scene: Scene, camera: Obj, world: Record) -> Record:
    bed_first = [photo_hit(scene, camera, p) for p in bed_samples(world)]
    if not all(
        name.startswith(
            ("Closed south hatch", "Permanent trellis", "Contrasting trellis")
        )
        for name in bed_first
    ):
        raise ValueError(
            f"Trellis survey reveals the bed despite closed shutters: {bed_first}."
        )
    if not all(
        not in_frame(scene, px)
        for px in camera_pixels(
            scene, camera, [(x, y, f.GOLD_TOP) for x, y in world["cameras"]]
        )
    ):
        raise ValueError("Trellis survey also reveals a camera mount.")
    edges = [
        (jamb, WALL_FACES[0] - 8, SIGHT_Z)
        for opening in world["openings"]
        for jamb in opening
    ]
    return {
        "jamb_edges_px": feature(scene, camera, edges),
        "concealed_bed_first_hits": bed_first,
        "survey_anchors_px": feature(
            scene, camera, [(x, -200, f.LOW_TAG_Z) for x in f.PROFILE_TAG_X]
        ),
    }


def query_mesh(scene: Scene, world: Record) -> Record:
    verdict = {}
    x0, x1 = world["east"]
    y0, y1 = world["north"]
    corners = list(product((x0, x1), (y0, y1)))
    middle = ((x0 + x1) // 2, (y0 + y1) // 2)
    for label, raw in zip("ABCD", world["cameras"], strict=True):
        camera = tuple(raw)
        optical_center = Vector(point_mm((*camera, SIGHT_Z)))
        expected_gaps = []
        first_hits = []
        for p in [*corners, middle]:
            path = [crossing(camera, p, face) for face in WALL_FACES]
            through = [
                i
                for i, (lo, hi) in enumerate(world["openings"], 1)
                if lo < min(path) and max(path) < hi
            ]
            aim = Vector(point_mm((*p, SIGHT_Z)))
            hit = first_hit(scene, optical_center, aim, 0.0)
            if (hit == "") != bool(through):
                raise ValueError(
                    f"Foliage or screen disagrees with corner aperture for {label}: {hit}."
                )
            if hit and not hit.startswith(
                ("Permanent trellis", "Contrasting trellis", "Trellis face stave")
            ):
                raise ValueError(f"Unexpected first blocker for {label}: {hit}.")

            expected_gaps.append(through[0] if through else None)
            first_hits.append(hit)
        all_corners = set(expected_gaps[:4])
        verdict[label] = {
            "center_opens": expected_gaps[-1],
            "corner_opens": expected_gaps[:4],
            "first_hits": first_hits,
            "one_bay": len(all_corners) == 1 and None not in all_corners,
        }
    if (
        "".join(label for label, fit in verdict.items() if fit["one_bay"])
        != world["answer"]
    ):
        raise ValueError(
            "The evaluated three-dimensional scene changed the checked answer."
        )
    return verdict


def garden(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    active: str | None = None
    scene: Scene
    covers: list[Obj] = []
    plugs: list[Obj] = []
    clippable_trellis: list[Obj] = []
    checked: dict[str, Record] = {}

    def prepare(capture: Capture) -> Scene:
        nonlocal active, scene, covers, plugs, clippable_trellis
        state = world_name(capture.variant, capture.view.id)
        if active != state:
            world = layout["worlds"][state]
            scene, covers, plugs, clippable_trellis = scene_for(world, request, preset)

            show([*covers, *plugs], False)
            bpy.context.view_layer.update()
            checked[state] = query_mesh(scene, world)
            show(covers, True)
            active = state

        role = role_for(capture.view.id)
        # The trellis is behind the first camera and beyond the third camera's
        # far image border. Cull those off-camera meshes to keep variable sun
        # bounce from distinguishing otherwise identical source projections.
        show(clippable_trellis, role in (2, 4))
        for index, plug in enumerate(plugs, 1):
            show([plug], role != index)
        scene.render.resolution_x, scene.render.resolution_y = (
            OVERHEAD_SIZE if role == 3 else SIZE
        )
        return scene

    def inspect(scene: Scene, camera: Obj, capture: Capture) -> Record:
        role = role_for(capture.view.id)
        state = world_name(capture.variant, capture.view.id)
        world = layout["worlds"][state]
        camera.data.type = "ORTHO"
        camera.data.ortho_scale = FILM_WIDTH
        if role == 3:
            camera.rotation_euler = (0, 0, 0)
        bpy.context.view_layer.update()
        hidden = role in (1, 3)
        if hidden:
            # Trellis trim lies inside this conservative bounding slab. Check
            # the separating view axis rather than testing isolated vertices.
            close = -100 if role == 3 else 100
            projected = camera_pixels(scene, camera, [(1000, close, SIGHT_Z)])[0]
            if (role == 1 and projected[2] >= 0) or (role == 3 and projected[1] >= 0):
                raise ValueError(
                    "Cannot cull a trellis mesh inside a survey camera cone."
                )
        handlers: dict[int, Any] = {3: witnessed_mounts, 4: witnessed_openings}
        observed = (
            witnessed_bed(scene, camera, world, role)
            if role <= 2
            else handlers[role](scene, camera, world)
        )
        return observed | {
            "world": state,
            "role": role,
            "projection": camera.data.type,
            "trellis_outside_view_culled": hidden,
            "camera_axis": list(camera_normal(camera)),
            "width_m": FILM_WIDTH,
        }

    def finish(_root: Path, captures: list[RenderedCapture]) -> Record:
        return {
            "layout": layout,
            "stage": request.stage,
            "extra_clutter": request.extra_clutter,
            "query_mesh": checked,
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

    return CaptureSession(prepare, inspect, finish_pool=finish)
