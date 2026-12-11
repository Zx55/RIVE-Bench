"""Shared Blender capture hooks and original-image visibility receipts."""

from collections.abc import Callable
from math import radians
from pathlib import Path

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Matrix, Vector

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
from spatial_benchmark.dataset.cases.case_014_park_staging_bays import assets
from spatial_benchmark.dataset.cases.case_014_park_staging_bays.layout import (
    BANK_ROUTE,
    BANK_START,
    BAYS,
    BEAM_DEPTH,
    DIMENSIONS,
    FRAME_HEIGHT,
    JOINS,
    PORTAL_FRONT_Y,
    PORTAL_POST_SPAN,
    REPAIR_JOINTS,
    REPAIR_RETURN,
    REPEATED_STUDS,
    ROUTE,
    SHARED_STUDS,
    Point,
    World,
    intersections,
    route_y,
    samples,
    shot,
    source_for_view,
    state_for_view,
)

Obj = bpy.types.Object
Scene = bpy.types.Scene
P3 = tuple[float, float, float]
ORIGINAL_INSET_PX = 18


def point(value: Point, z: float = 0.0) -> P3:
    return value[0] / 1000, value[1] / 1000, z


def camera_object(name: str, original: int) -> Obj:
    specification = shot(original)
    eye, aim = Vector(specification["eye"]), Vector(specification["aim"])
    backward = (eye - aim).normalized()
    axis = Vector((1, 0, 0))
    right = (axis - axis.dot(backward) * backward).normalized()
    up = backward.cross(right).normalized()
    matrix = Matrix((right, up, backward)).transposed() @ Matrix.Rotation(
        radians(specification["roll"]), 3, "Z"
    )
    obj = bpy.data.objects.new(name, bpy.data.cameras.new(name))
    bpy.context.collection.objects.link(obj)
    obj.location = eye
    obj.rotation_euler = matrix.to_euler()
    obj.data.type = "ORTHO"
    obj.data.ortho_scale = specification["width_m"]
    obj.data.clip_end = 120.0
    return obj


def configure(scene: Scene, preset: RenderPreset, request: RenderRequest) -> None:
    g.configure_render(
        scene,
        preset.width,
        preset.height,
        preset.threads,
        request.samples or preset.samples,
    )
    scene.render.image_settings.color_mode = "RGB"
    scene.cycles.max_bounces = 2
    scene.cycles.diffuse_bounces = 0
    scene.cycles.glossy_bounces = 0
    scene.cycles.use_adaptive_sampling = False
    scene.world.use_nodes = True
    bg = scene.world.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (0.78, 0.85, 0.95, 1)
    bg.inputs["Strength"].default_value = 0.42
    bpy.ops.object.light_add(type="SUN", location=(10, -5, 11))
    sun = bpy.context.object
    sun.name = "Soft late afternoon sunlight"
    sun.rotation_euler = Vector((0.29, 0.16, -1)).to_track_quat("-Z", "Y").to_euler()
    sun.data.energy = 1.4
    sun.data.angle = radians(14)


def chart(scene: Scene, camera: Obj, original: int) -> Callable[[P3], list[float]]:
    width, height = DIMENSIONS[original]

    def project(corner: P3) -> list[float]:
        coordinate = world_to_camera_view(scene, camera, Vector(corner))
        return [round(coordinate.x * width, 3), round((1 - coordinate.y) * height, 3)]

    return project


def in_frame(pixel: list[float], view: int, margin: int = ORIGINAL_INSET_PX) -> bool:
    return all(
        margin < position < length - margin
        for position, length in zip(pixel, DIMENSIONS[view], strict=True)
    )


def reader(scene: Scene, camera: Obj) -> Callable[[P3], str]:
    back = camera.matrix_world.to_3x3() @ Vector((0, 0, 1))
    deps = bpy.context.evaluated_depsgraph_get()

    def hit(coordinate: P3) -> str:
        origin = Vector(coordinate) + back * 18.0
        cast, _, _, _, obj, _ = scene.ray_cast(deps, origin, -back, distance=36)
        return obj.name if cast and obj else ""

    return hit


def crossings(
    world: World,
    path: tuple[Point, ...],
    original: int,
    project: Callable[[P3], list[float]],
    ray: Callable[[P3], str],
) -> dict[str, Record]:
    rows = {}
    for x, y in intersections(path, world.curve()):
        distance = int(x)
        coordinates = {
            "crossing": (float(x) / 1000, float(y) / 1000, -0.002),
            "before": (
                float(x - 155) / 1000,
                route_y(path, distance - 155) / 1000,
                assets.STRIPE_Z,
            ),
            "after": (
                float(x + 155) / 1000,
                route_y(path, distance + 155) / 1000,
                assets.STRIPE_Z,
            ),
        }
        pixels = {key: project(p) for key, p in coordinates.items()}
        if not all(in_frame(pixel, original, margin=26) for pixel in pixels.values()):
            continue
        hits = {key: ray(p) for key, p in coordinates.items()}
        rows[str(distance)] = {"marks": pixels, "ray_hits": hits}
    return rows


def repeated_joint_witnesses(
    original: int, project: Callable[[P3], list[float]], ray: Callable[[P3], str]
) -> Record:
    fixtures = {"shared": SHARED_STUDS}
    if original == 3:
        fixtures["next_bend"] = REPEATED_STUDS
    measurements = {}
    for name, studs in fixtures.items():
        x, y, hand = REPAIR_JOINTS[name]
        chart_points = {
            "elbow": point((x, y), 0.015),
            "negative_arm": point((x, y - REPAIR_RETURN // 2), 0.015),
            "positive_arm": point((x, y + REPAIR_RETURN // 2), 0.015),
        }
        hit = ray(chart_points["negative_arm" if hand < 0 else "positive_arm"])
        if not hit.startswith(f"{name} asphalt turned seam"):
            raise ValueError(
                f"The keyed paving joint is occluded in view {original}: {hit}."
            )
        measurements[name] = {
            "studs": [project(point(location, 0.038)) for location in studs],
            **{key: project(location) for key, location in chart_points.items()},
        }
    return measurements


def route_coverage(
    world: World,
    path: tuple[Point, ...],
    original: int,
    project: Callable[[P3], list[float]],
    ray: Callable[[P3], str],
) -> Record:
    visible = []
    for index, route_point in enumerate(samples(path)):
        coordinate = point(route_point, assets.STRIPE_Z)
        pixel = project(coordinate)
        if not in_frame(pixel, original):
            continue
        hit = ray(coordinate)
        kind = ""
        if "bronze inlay" in hit:
            kind = "inlay"
        elif "slotted steel trench" in hit:
            kind = "drain"
        elif (
            "service sill" in hit
            or "outside sill" in hit
            or "checker tile" in hit
            or "survey socket" in hit
        ):
            kind = "anchor"
        visible.append([index, *pixel, kind, hit])
    marks = crossings(world, path, original, project, ray)
    joins = {}
    for key, (locations, description) in JOINS.items():
        if original not in map(int, key.split("-")):
            continue
        projected = [project(point(location)) for location in locations]
        hits = [ray(point(location)) for location in locations]
        joins[key] = {"marks": projected, "hits": hits, "description": description}
    target_locations = {
        "route_start": point(ROUTE[0]),
        "start_sill": (-0.245, ROUTE[0][1] / 1000, 0.042),
        "socket": point(ROUTE[-1], 0.067),
        "bank_turn_in": point(BANK_START),
        "checker": ((BANK_START[0] - 362) / 1000, BANK_START[1] / 1000, 0.042),
    }
    named = {
        key: {"mark": project(location), "hit": ray(location)}
        for key, location in target_locations.items()
        if in_frame(project(location), original)
    }
    if original == 6:
        for bay, x in BAYS.items():
            location = (x / 1000, assets.FLOOR_MARK_Y / 1000, 0.032)
            named[f"floor:{bay}"] = {"mark": project(location), "hit": ray(location)}
    returns = {
        "north_edge_pixels": [project((x, 5.2, 0)) for x in (0, 45)],
        "south_edge_pixels": [project((x, -5.2, 0)) for x in (0, 45)],
        "balancing_center_pixel": project((27.4, 0, 0)),
    }
    return {
        "crossings": marks,
        "coverage": visible,
        "joins": joins,
        "repeated_joints": repeated_joint_witnesses(original, project, ray)
        if original in (1, 3)
        else {},
        "features": named,
        "unphotographed_returns": returns,
    }


def beam_evidence(
    world: World, project: Callable[[P3], list[float]], ray: Callable[[P3], str]
) -> Record:
    samples = {}
    front = PORTAL_FRONT_Y / 1000
    for bay, x in BAYS.items():
        z = world.beam_undersides[bay] / 1000
        beam = [(x + delta, front - 0.021, z) for delta in (-640, -320, 0, 320, 640)]
        beam = [(px / 1000, y, z) for px, y, z in beam]
        tabs = [
            ((x + side * PORTAL_POST_SPAN) / 1000, front - 0.0285, FRAME_HEIGHT / 1000)
            for side in (-1, 1)
        ]
        samples[bay] = {
            "underside": [project(p) for p in beam],
            "beam_face_hits": [ray((px, y, pz + 0.029)) for px, y, pz in beam],
            "tabs": [project(p) for p in tabs],
            "tab_hits": [ray(p) for p in tabs],
            "sign": project((x / 1000, front - 0.037, 2.69)),
        }
    return {"beams": samples, "ground_row": project((37.86, front, 0.0))[1]}


def park(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    scene = g.scene()
    configure(scene, preset, request)
    mats = assets.palette(request.stage != "prototype")
    cube(
        "Outer courtyard base below the trenches",
        (22.4, 0, -0.103),
        (52, 18, 0.120),
        mats["grout"],
        0,
    )
    assets.outside_anchors(mats)
    assets.landmarks(mats)
    beams = assets.bay_finishes(mats)
    assets.park_props(mats, request.extra_clutter)
    cache: dict[str, tuple[Obj, ...]] = {}

    def prepare(capture: Capture) -> Scene:
        original = source_for_view(capture.view.id)
        state = state_for_view(capture.variant, capture.view.id)
        if state.name not in cache:
            cache[state.name] = (
                assets.pavement(state, mats),
                assets.drains(state, mats),
                assets.bronze(state, mats),
            )
        for name, parts in cache.items():
            for part in parts:
                part.hide_render = name != state.name
                part.hide_set(name != state.name)
        for bay, beam in beams.items():
            beam.location.z = (state.beam_undersides[bay] + BEAM_DEPTH / 2) / 1000
        scene.render.resolution_x, scene.render.resolution_y = DIMENSIONS[original]
        if scene.objects.get(capture.view.name) is None:
            camera_object(capture.view.name, original)
        return scene

    def inspect(scene: Scene, camera: Obj, capture: Capture) -> Record:
        original = source_for_view(capture.view.id)
        control = capture.view.id // 10
        state = state_for_view(capture.variant, capture.view.id)
        project = chart(scene, camera, original)
        ray = reader(scene, camera)
        result = {
            "original": original,
            "control": control,
            "state": state.name,
            "size": DIMENSIONS[original],
            "width_mm": round(camera.data.ortho_scale * 1000),
            "camera_type": camera.data.type,
            "camera_backward": list(camera.matrix_world.to_3x3() @ Vector((0, 0, 1))),
        }
        if original == 7:
            return result | beam_evidence(state, project, ray)
        path = BANK_ROUTE if original == 6 else ROUTE
        if control:
            return result | {
                "crossings": crossings(state, path, original, project, ray)
            }
        return result | route_coverage(state, path, original, project, ray)

    def finish(output: Path, rendered: list[RenderedCapture]) -> Record:
        return {
            "authored_layout": layout,
            "stage": request.stage,
            "extra_clutter": request.extra_clutter,
            "direct_ray_isolation": "The changeable flush geometry has no secondary visibility. Fixed surroundings are fully shaded.",
            "frames": [
                {
                    "variant": item.capture.variant,
                    "view": item.capture.view.id,
                    "sha256": item.sha256,
                    "camera": item.camera,
                    "findings": item.findings,
                }
                for item in rendered
            ],
        }

    return CaptureSession(prepare, inspect_capture=inspect, finish_pool=finish)
