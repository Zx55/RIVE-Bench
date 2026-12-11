"""Render real bounded mirror returns and audit the solver-facing mesh evidence."""

from math import pi
from pathlib import Path

import bpy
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
from spatial_benchmark.dataset.cases.case_007_watering_wand import fixtures as f
from spatial_benchmark.dataset.cases.case_007_watering_wand.layout import (
    CHART_SIZE,
    FOCAL,
    OPT_SIZE,
    RING_IDS,
    WORLDS,
    V3,
    World,
    chart_frame,
    decode,
    option_answers,
    reflect,
)

Object = bpy.types.Object
Scene = bpy.types.Scene


def setup_camera(scene: Scene, camera: Object, role: int, world: World) -> None:
    camera.data.clip_start = 0.02
    camera.data.sensor_fit = "HORIZONTAL"
    camera.data.sensor_width = 36
    if role in (1, 2):
        hood = world.hoods[role - 1]
        fx, fy = hood.forward()
        camera.location = hood.camera()
        camera.rotation_euler = Vector((fx, fy, 0)).to_track_quat("-Z", "Y").to_euler()
        camera.data.lens = 36 * FOCAL[role - 1] / OPT_SIZE[0]
    else:
        x, y, width = chart_frame(role)
        camera.data.type = "ORTHO"
        camera.data.ortho_scale = width
        camera.rotation_euler = (0, 0, 0) if role < 5 else (pi / 2, 0, 0)
        camera.location = (x, y, 10) if role < 5 else (x, -7, y)
    bpy.context.view_layer.update()
    scene.camera = camera


def px(scene: Scene, camera: Object, point: V3) -> tuple[float, float]:
    folded = world_to_camera_view(scene, camera, Vector(point))
    return (
        round(folded.x * scene.render.resolution_x, 5),
        round((1 - folded.y) * scene.render.resolution_y, 5),
    )


def front_ray(
    scene: Scene, origin: Vector, aim: Vector, distance: float = 100
) -> tuple[Vector, Vector, str]:
    hit, point, n, _, obj, _ = scene.ray_cast(
        bpy.context.evaluated_depsgraph_get(),
        origin,
        aim.normalized(),
        distance=distance,
    )
    return point, n, obj.name if hit else "none"


def view_marks(scene: Scene, camera: Object, marks: dict[str, V3], role: int) -> Record:
    down = Vector((0, 0, 1)) if role < 5 else Vector((0, -1, 0))
    chart = {}
    for name, point in marks.items():
        u, v = px(scene, camera, point)
        origin = Vector(point) + down * 15
        _, _, actual = front_ray(scene, origin, -down)
        expect = "First-surface survey stripe" if name == "mirror line" else name
        if (
            not (10 < u < CHART_SIZE[0] - 10 and 10 < v < CHART_SIZE[1] - 10)
            or actual != expect
        ):
            raise ValueError(
                f"Role {role} lost physical mark {name} at pixel {(u, v)} to {actual}."
            )
        chart[name] = [u, v]
    return chart


def verify_tethers(scene: Scene, world: World) -> Record:
    start = Vector(world.tag)
    clear: dict[str, bool] = {}
    for name, coord in zip(RING_IDS, world.sockets, strict=True):
        end = Vector(coord)
        travel = end - start
        direction = travel.normalized()
        origin = start + direction * (world.radius + 0.001)
        _, _, obstacle = front_ray(
            scene, origin, direction, (end - origin).length - 0.040
        )
        if obstacle != "none":
            raise ValueError(f"Fixture {obstacle} interrupts tether {name}.")
        clear[name] = True
    return clear


def inspect_optics(
    scene: Scene, camera: Object, world: World, role: int, covered: bool
) -> Record:
    hood = world.hoods[role - 1]
    eye = Vector(hood.camera())
    virtual = Vector(reflect(world.tag, hood))
    forward = (virtual - eye).normalized()
    right = forward.cross(Vector((0, 0, 1))).normalized()
    up = right.cross(forward).normalized()
    mirror_name = f"Mirror {role} {'opaque cover' if covered else 'reflecting face'}"
    samples = []
    first_return = None
    for vert in (0, -0.4, 0.4):
        for lateral in (0, -0.4, 0.4):
            target = virtual + world.radius * (right * lateral + up * vert)
            direction = (target - eye).normalized()
            point, normal, first = front_ray(scene, eye, direction)
            if first != mirror_name:
                raise ValueError(
                    f"Role {role} intended {mirror_name}, first hit {first}."
                )
            if first_return is None:
                first_return = tuple(round(v, 7) for v in point)

            second = "Absorbed"
            if not covered:
                outgoing = direction - 2 * direction.dot(normal) * normal
                _, _, second = front_ray(scene, point + outgoing * 0.0005, outgoing)
                if second != "Violet ceramic clasp":
                    raise ValueError(f"Role {role} return hits {second}.")
            samples.append([first, second])

    projected = px(scene, camera, tuple(virtual))
    if not all(
        35 < x < extent - 35 for x, extent in zip(projected, OPT_SIZE, strict=True)
    ):
        raise ValueError(f"Role {role} marker is cropped at {projected}.")
    real = world_to_camera_view(scene, camera, Vector(world.tag))
    if real.z > 0 and 0 <= real.x <= 1 and 0 <= real.y <= 1:
        raise ValueError("Direct target projection entered a mirror photograph.")

    # A mathematical single bounce and every sampled physical specular path agree.
    return {
        "projected_clasp_center": list(projected),
        "finite_hits": samples,
        "central_face_xyz": list(first_return),
        "all_tethers_clear_at_mesh": verify_tethers(scene, world),
    }


def atelier(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    scene = g.scene()
    g.configure_render(
        scene, preset.width, preset.height, preset.threads, preset.samples
    )
    scene.view_settings.view_transform = "Standard"
    scene.cycles.use_denoising = False
    scene.cycles.diffuse_bounces = 0
    scene.cycles.glossy_bounces = 2
    scene.cycles.max_bounces = 3
    scene.render.image_settings.color_mode = "RGB"
    scene.world.use_nodes = True
    ambient = scene.world.node_tree.nodes.get("Background")
    ambient.inputs["Color"].default_value = (0.045, 0.074, 0.057, 1)
    ambient.inputs["Strength"].default_value = 1
    mats = f.palette()
    rolling: list[Object] = []
    marks: dict[str, V3] = {}

    def prepare(capture: Capture) -> Scene:
        nonlocal rolling, marks
        for obj in rolling:
            bpy.data.objects.remove(obj, do_unlink=True)
        before = set(scene.objects)

        role, name, covered = decode(capture.variant, capture.view.id)
        world = WORLDS[name]
        scene.render.resolution_x, scene.render.resolution_y = (
            OPT_SIZE if role < 3 else CHART_SIZE
        )
        if role < 3:
            for idx, hood in enumerate(world.hoods):
                f.mirror(
                    idx,
                    hood,
                    mats,
                    covered and idx == role - 1,
                    concealed=idx != role - 1,
                )
            f.layout_hood(world.hoods[role - 1], role - 1, mats)
            f.clasp(world, mats)
            rack_objects = set(scene.objects)
            f.eye_rack(world, mats, surveyed=False)
            for fixture in set(scene.objects) - rack_objects:
                fixture.hide_render = True
            marks = {}
        elif role < 5:
            marks = f.survey_floor(
                role, world, mats, request.extra_clutter or request.stage == "realistic"
            )
        else:
            marks = f.rack_survey(
                world, mats, request.extra_clutter or request.stage == "realistic"
            )

        rolling = [obj for obj in scene.objects if obj not in before]
        return scene

    def inspect(state: Scene, camera: Object, capture: Capture) -> Record:
        role, name, covered = decode(capture.variant, capture.view.id)
        world = WORLDS[name]
        setup_camera(state, camera, role, world)
        found = (
            inspect_optics(state, camera, world, role, covered)
            if role < 3
            else view_marks(state, camera, marks, role)
        )
        return {
            "role": role,
            "world": name,
            "covered": covered,
            "answer": option_answers(world),
            "native": list(OPT_SIZE if role < 3 else CHART_SIZE),
            "evidence": found,
        }

    def finish(_output: Path, captures: list[RenderedCapture]) -> Record:
        return {
            "stage": request.stage,
            "authored_layout": layout,
            "extra_clutter": request.extra_clutter,
            "captures": [
                {
                    "variant": item.capture.variant,
                    "view": item.capture.view.id,
                    "path": item.capture.relative_path.as_posix(),
                    "sha256": item.sha256,
                    "camera": item.camera,
                    "findings": item.findings,
                }
                for item in captures
            ],
        }

    return CaptureSession(prepare, inspect_capture=inspect, finish_pool=finish)
