"""Render connected building views and independently inspect native source witnesses."""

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
from spatial_benchmark.dataset.cases.case_008_arts_center import fixtures as f
from spatial_benchmark.dataset.cases.case_008_arts_center.layout import (
    FACADE_Y,
    OPTIONS,
    RISE,
    START_X,
    TER_X,
    WORLDS,
    Point,
    World,
    camera_pose,
    passages,
    role_and_world,
    shift,
    window_x,
)

Scene = bpy.types.Scene
Object = bpy.types.Object


def light(scene: Scene) -> Object:
    scene.world.use_nodes = True
    node = scene.world.node_tree.nodes["Background"]
    node.inputs["Color"].default_value = (0.82, 0.88, 0.94, 1)
    node.inputs["Strength"].default_value = 0.62
    bpy.ops.object.light_add(type="SUN", location=(0, 0, 10))
    sun = bpy.context.object
    sun.name = "Soft daylight through the gallery court"
    sun.rotation_euler = (0.19, -0.31, 0.08)
    sun.data.energy = 1.23
    sun.data.angle = 0.22
    return sun


def indoor_lights(world: World) -> list[Object]:
    lamps = []
    for i, anchor in enumerate(world.render_origins(), 1):
        for x in (-2.8, 2.8):
            eye = shift(anchor, (x, -4.2, 4.72))
            aim = shift(anchor, (x, 1.5, 1.9))
            lamp = area(eye, 3.0, 775)
            lamp.name = f"Gallery pendant {i} {x}"
            lamp.rotation_euler = (
                (Vector(aim) - lamp.location).to_track_quat("-Z", "Y").to_euler()
            )
            lamp["source_room"] = i
            lamps.append(lamp)
    return lamps


def isolate_lighting(scene: Scene, role: int, lamp: Object) -> None:
    lamp.hide_render = role < 4
    sky = scene.world.node_tree.nodes["Background"]
    sky.inputs["Strength"].default_value = 0.62 if role >= 4 else 0.0
    for ob in scene.objects:
        if ob.type == "LIGHT" and ob != lamp:
            ob.hide_render = ob.get("source_room", 0) != role
        if ob.type in {"MESH", "FONT"}:
            room = ob.get("source_room", 0)
            stable = not ob.name.startswith(("Terrace ", "Window "))
            region = (
                4
                if ob.name.startswith("Terrace ")
                else 5
                if ob.name.startswith(("Window A ", "Window C "))
                else 6
            )
            ob.hide_render = role >= 4 and (
                room > 0
                or ob.name.startswith("Level passage ")
                or (not stable and role != region)
            )
            if role <= 3:
                ob.visible_shadow = room == role
            else:
                # Out-of-role elevations cannot change the illumination of a retained survey.
                ob.visible_shadow = not ob.hide_render


def optical_setup(scene: Scene, camera: Object, role: int, world: World) -> Vector:
    eye, aim, lens, ortho = camera_pose(role, world)
    camera.location = eye
    axis = (Vector(aim) - camera.location).normalized()
    camera.rotation_euler = axis.to_track_quat("-Z", "Y").to_euler()
    camera.data.type = "ORTHO" if ortho else "PERSP"
    if ortho:
        camera.data.ortho_scale = lens
    else:
        camera.data.sensor_fit = "HORIZONTAL"
        camera.data.sensor_width = 36 * 1320 / 1450 if role == 2 else 36
        camera.data.lens = lens
    scene.render.resolution_x = 1320 if role == 2 else 1450
    scene.render.resolution_y = 1010 if ortho else 905
    camera.data.clip_end = 100.0
    bpy.context.view_layer.update()
    return axis


def visible_pixel(
    scene: Scene, camera: Object, axis: Vector, point: Point, name: str
) -> list[float]:
    target = Vector(point)
    uv = world_to_camera_view(scene, camera, target)
    start = target - axis * 18 if camera.data.type == "ORTHO" else camera.location
    direction = axis if camera.data.type == "ORTHO" else (target - start).normalized()
    result = scene.ray_cast(bpy.context.evaluated_depsgraph_get(), start, direction)
    hit = result[4].name if result[0] else "nothing"
    if not (0.008 < uv.x < 0.992 and 0.008 < uv.y < 0.992) or hit != name:
        raise ValueError(
            f"Source witness {name} missed at {tuple(round(float(v), 4) for v in uv)}; ray hit {hit}."
        )
    return [
        round(uv.x * scene.render.resolution_x, 4),
        round((1 - uv.y) * scene.render.resolution_y, 4),
    ]


def stair_witnesses(role: int, world: World) -> list[tuple[Point, str]]:
    approach, split, ret = world.render_origins()
    if role == 1:
        runs = (("Approach", approach, START_X, world.approach, 1),)
    elif role == 2:
        runs = tuple(
            (name, split, 1.4 * sign, count, sign)
            for name, sign, count in zip(
                ("Left branch", "Right branch"), (-1, 1), world.split, strict=True
            )
        )
    else:
        runs = (("Return", ret, START_X, world.return_rises, 1),)
    return [
        (f.run_step_point(anchor, start, sign, index), name)
        for tag, anchor, start, count, sign in runs
        for index, name in enumerate(f.step_noses(tag, count), 1)
    ]


def exterior_witnesses(role: int, world: World) -> list[tuple[Point, str]]:
    ey = FACADE_Y
    center = {4: 0, 5: 17.5, 6: -17.5}[role]
    facts = [((center, ey + 0.025, -0.10), "Continuous red stone datum")]
    if role == 4:
        for i, (x, (floor, canopy)) in enumerate(
            zip(TER_X, world.terrace_bounds, strict=True)
        ):
            facts.append(
                ((x + 1.46, ey + 1.612, RISE * floor - 0.05), f"Terrace {i} floor")
            )
            facts.append(
                ((x, ey + 1.752, RISE * canopy + 0.116), f"Terrace {i} canopy")
            )
    else:
        chosen = (0, 2) if role == 5 else (1, 3)
        facts.extend(
            (
                (window_x(idx), ey + 0.194, RISE * world.sills[idx] - 0.048),
                f"Window {tuple(OPTIONS)[idx]} sill",
            )
            for idx in chosen
        )
    return facts


def physical_dimensions(scene: Scene, world: World) -> Record:
    def top(ob: Object) -> float:
        return max((ob.matrix_world @ Vector(v))[2] for v in ob.bound_box)

    def bottom(ob: Object) -> float:
        return min((ob.matrix_world @ Vector(v))[2] for v in ob.bound_box)

    reference = scene.objects["Continuous red stone datum"]
    start = scene.objects["Lower public stair hall slate floor"]
    known = {
        "datum_and_start_top_mm": [
            round(top(reference) * 1000),
            round(top(start) * 1000),
        ],
        "rise_mm": {},
        "landings_mm": [
            round(top(scene.objects[f"{name} upper landing"]) * 1000)
            for name in ("Approach", "Left branch", "Right branch", "Return")
        ],
        "exterior_floor_mm": [
            round(top(scene.objects[f"Terrace {i} floor"]) * 1000) for i in range(2)
        ],
        "exterior_soffit_mm": [
            round(bottom(scene.objects[f"Terrace {i} canopy"]) * 1000) for i in range(2)
        ],
        "window_sill_mm": [
            round(top(scene.objects[f"Window {letter} sill"]) * 1000)
            for letter in OPTIONS
        ],
    }
    for name, count in zip(
        ("Approach", "Left branch", "Right branch", "Return"),
        (world.approach, *world.split, world.return_rises),
        strict=True,
    ):
        heights = [
            round(top(scene.objects[f"{name} tread and riser {i:02}"]) * 1000)
            for i in range(1, count + 1)
        ]
        known["rise_mm"][name] = [
            b - a for a, b in zip(heights[:-1], heights[1:], strict=True)
        ]
        if any(v != 180 for v in known["rise_mm"][name]):
            raise ValueError(f"Nonuniform evaluated rise in {name}")
    return known


def audit_level_paths(scene: Scene, world: World) -> list[Record]:
    graph = bpy.context.evaluated_depsgraph_get()
    result = []
    for index, run in enumerate(passages(world), 1):
        errors = []
        for start, end in zip(run[:-1], run[1:], strict=True):
            for i in range(21):
                point = Vector(start).lerp(Vector(end), i / 20)
                hit = scene.ray_cast(
                    graph,
                    point + Vector((0, 0, 0.107)),
                    Vector((0, 0, -1)),
                    distance=0.235,
                )
                if hit[0] and hit[4].name.endswith("closed identical door panel"):
                    hit = scene.ray_cast(
                        graph,
                        point + Vector((0, 0, 0.005)),
                        Vector((0, 0, -1)),
                        distance=0.023,
                    )
                error = abs(hit[1].z - point.z) if hit[0] else 1.0
                errors.append(error)
        if max(errors) > 0.008:
            raise ValueError(
                f"Level path {index} is not floor-supported; maximum error {max(errors):.4f}."
            )
        result.append(
            {
                "run": index,
                "sample_count": len(errors),
                "maximum_floor_error_mm": round(max(errors) * 1000, 4),
            }
        )
    return result


def arts_center(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    scene = g.scene()
    g.configure_render(
        scene,
        preset.width,
        preset.height,
        preset.threads,
        request.samples or preset.samples,
    )
    scene.render.image_settings.color_mode = "RGB"
    scene.view_settings.view_transform = "Standard"
    scene.cycles.max_bounces = 2
    scene.cycles.diffuse_bounces = 0
    scene.cycles.use_denoising = False
    scene.cycles.seed = 7431
    sun = light(scene)
    gray = request.stage == "prototype"
    palette = f.palette(gray)
    active = None
    rolling: list[Object] = []
    measures: Record = {}

    def prepare(capture: Capture) -> Scene:
        nonlocal active, rolling, measures
        _, name = role_and_world(capture.variant, capture.view.id)
        if name != active:
            for ob in rolling:
                bpy.data.objects.remove(ob, do_unlink=True)
            existing = set(scene.objects)
            world = WORLDS[name]
            f.interior(world, palette, not gray, request.extra_clutter)
            f.corridor_meshes(world, palette)
            f.exterior(world, palette, not gray, request.extra_clutter)
            indoor_lights(world)
            bpy.context.view_layer.update()
            measures = physical_dimensions(scene, world)
            measures["connectors"] = audit_level_paths(scene, world)
            active = name
            rolling = [obj for obj in scene.objects if obj not in existing]
        return scene

    def inspect(state: Scene, camera: Object, capture: Capture) -> Record:
        role, name = role_and_world(capture.variant, capture.view.id)
        world = WORLDS[name]
        isolate_lighting(state, role, sun)
        direction = optical_setup(state, camera, role, world)
        required = (
            stair_witnesses(role, world)
            if role <= 3
            else exterior_witnesses(role, world)
        )
        observed = {
            key: visible_pixel(state, camera, direction, point, key)
            for point, key in required
        }
        return {
            "role": role,
            "world": name,
            "answer": world.answer(),
            "size": [state.render.resolution_x, state.render.resolution_y],
            "camera_type": camera.data.type,
            "dimensions": measures,
            "source_witnesses": observed,
        }

    def finish(output: Path, captures: list[RenderedCapture]) -> Record:
        return {
            "case_id": "arts_center_terrace",
            "stage": request.stage,
            "authored_layout": layout,
            "captures": [
                {
                    "view": c.capture.view.id,
                    "variant": c.capture.variant,
                    "path": c.capture.relative_path.as_posix(),
                    "sha256": c.sha256,
                    "camera": c.camera,
                    "findings": c.findings,
                }
                for c in captures
            ],
        }

    return CaptureSession(prepare, inspect_capture=inspect, finish_pool=finish)
