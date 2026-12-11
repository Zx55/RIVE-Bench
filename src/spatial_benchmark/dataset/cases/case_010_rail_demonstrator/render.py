"""Native Blender survey with independent mesh visibility and clearance receipts."""

from math import cos, dist, sin
from pathlib import Path

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Matrix, Vector

from spatial_benchmark.blender import geometry as g
from spatial_benchmark.dataset.authoring.spec import (
    Capture,
    CaptureSession,
    Record,
    RenderedCapture,
    RenderRequest,
)
from spatial_benchmark.dataset.case import RenderPreset
from spatial_benchmark.dataset.cases.case_010_rail_demonstrator import fixtures as f
from spatial_benchmark.dataset.cases.case_010_rail_demonstrator.layout import (
    ARM_LOCATORS,
    ARM_SIZE,
    ARM_Z,
    DECK_Z,
    FILM_SIZE,
    FILMS,
    FLOOR_Z,
    LOCATORS,
    SUPPORT_CENTERS,
    SUPPORT_HALF_WIDTH,
    Film,
    XYZ,
    decode,
)
from spatial_benchmark.dataset.cases.case_010_rail_demonstrator.motion import (
    CARRIER_RADIUS,
    PAD_RADIUS,
    STOPS,
    WORLDS,
    Point,
    World,
    arclength,
    at_fraction,
    routes,
)

Obj = bpy.types.Object
Scene = bpy.types.Scene
HOOD_WALLS = (
    (970, -665, 2050, -645),
    (970, 645, 2050, 665),
    *(
        (x, y1, x + 20, y2)
        for x in (970, 2030)
        for y1, y2 in ((-645, -595), (-319, 319), (595, 645))
    ),
)


def lighting(scene: Scene) -> None:
    scene.world.use_nodes = True
    ambient = scene.world.node_tree.nodes.get("Background")
    ambient.inputs["Color"].default_value = (0.89, 0.91, 0.94, 1)
    ambient.inputs["Strength"].default_value = 0.46
    bpy.ops.object.light_add(type="SUN", location=(0.4, -1.2, 8))
    sunlight = bpy.context.object
    sunlight.name = "Soffit fill"
    sunlight.rotation_euler = (0.29, -0.23, 0.11)
    sunlight.data.energy = 1.3
    sunlight.data.angle = 0.20


def camera_transform(camera: Obj, film: Film) -> Vector:
    camera.location = film.eye
    direction = (Vector(film.aim) - camera.location).normalized()
    approximate = Vector((film.sign, 0, 0))
    frame_x = (approximate - direction * direction.dot(approximate)).normalized()
    frame_y = frame_x.cross(direction)
    u = cos(film.roll) * frame_x + sin(film.roll) * frame_y
    v = cos(film.roll) * frame_y - sin(film.roll) * frame_x
    camera.rotation_euler = Matrix((u, v, -direction)).transposed().to_euler()
    camera.data.type = "ORTHO"
    camera.data.ortho_scale = film.width
    bpy.context.view_layer.update()
    return direction


def px(scene: Scene, camera: Obj, point: XYZ) -> list[float]:
    uv = world_to_camera_view(scene, camera, Vector(f.meters(point)))
    return [
        round(uv.x * scene.render.resolution_x, 5),
        round((1 - uv.y) * scene.render.resolution_y, 5),
    ]


def hit(scene: Scene, direction: Vector, point: XYZ) -> str:
    origin = Vector(f.meters(point)) - direction * 15
    result = scene.ray_cast(bpy.context.evaluated_depsgraph_get(), origin, direction)
    return result[4].name if result[0] else "none"


def in_frame(scene: Scene, image: list[float]) -> bool:
    w, h = scene.render.resolution_x, scene.render.resolution_y
    return 10 < image[0] < w - 10 and 10 < image[1] < h - 10


def marker(
    scene: Scene, camera: Obj, direction: Vector, point: XYZ, name: str
) -> list[float]:
    image = px(scene, camera, point)
    witnessed = hit(scene, direction, point)
    if not in_frame(scene, image) or witnessed != name:
        raise ValueError(f"Lost {name}: pixel {image}, first hit {witnessed}.")
    return image


def point_box_distance(point: Point, box: tuple[float, float, float, float]) -> float:
    px_xy = tuple(
        max(lo - value, 0, value - hi)
        for value, lo, hi in zip(point, box[:2], box[2:], strict=True)
    )
    return dist(px_xy, (0, 0))


def clearances(world: World) -> Record:
    spans = []
    for path in routes(world.connector).values():
        length = arclength(path)
        samples = 280
        minimum = min(
            point_box_distance(at_fraction(path, i / samples), wall)
            for i in range(samples + 1)
            for wall in HOOD_WALLS
        )
        spans.append(minimum - length / (2 * samples) - CARRIER_RADIUS - 1)
    assert min(spans) > 15
    assert 1389 - 1279 == 110

    endpoint = STOPS[world.occupancies[-1][0]]
    gap = min(
        point_box_distance(
            endpoint,
            (
                x - SUPPORT_HALF_WIDTH,
                y - SUPPORT_HALF_WIDTH,
                x + SUPPORT_HALF_WIDTH,
                y + SUPPORT_HALF_WIDTH,
            ),
        )
        for x, y in SUPPORT_CENTERS
    )
    clearance = gap - world.arm_radius - 20
    assert clearance > 50
    return {
        "moving_shell_to_hood_walls_lower_mm": round(min(spans), 6),
        "above_shell_mm": 110,
        "full_arm_sweep_to_supports_lower_mm": round(clearance, 6),
    }


def open_guide_count(scene: Scene, direction: Vector, world: World) -> int:
    count = 0
    for path in routes(world.connector).values():
        for i in range(1, 32):
            x, y = at_fraction(path, i / 32)
            if min(dist((x, y), stop) for stop in STOPS) < 42:
                continue
            observed = hit(scene, direction, (x, y, DECK_Z + 11))
            if "guide floor" not in observed:
                raise ValueError(f"Open guide at {(x, y)} is blocked by {observed}.")
            count += 1
    return count


def hidden_surfaces(scene: Scene, direction: Vector, world: World) -> Record:
    rail_count = 0
    pad_count = 0
    closed_cover = {
        "Opaque blue bridge cover",
        "Hood mounting screw",
        "Museum bridge grille",
    }
    for path in routes(world.connector).values():
        for i in range(25):
            x, y = at_fraction(path, i / 24)
            if not 1040 <= x <= 1980:
                continue
            for dy in (-61, 0, 61):
                found = hit(scene, direction, (x, y + dy, DECK_Z + 17))
                if not any(found.startswith(name) for name in closed_cover):
                    raise ValueError(
                        f"Closed hood exposes part of a rail around {(x, y + dy)}: {found}."
                    )
                rail_count += 1

    for x, y in world.pads:
        for dx, dy in (
            (0, 0),
            (-PAD_RADIUS, 0),
            (PAD_RADIUS, 0),
            (0, -PAD_RADIUS),
            (0, PAD_RADIUS),
        ):
            found = hit(scene, direction, (x + dx, y + dy, FLOOR_Z + 21))
            if found.startswith("Covered pad") or found == "none":
                raise ValueError("A receiver can be seen through the rail deck.")
            pad_count += 1
    return {"hidden_guide_rays": rail_count, "hidden_pad_rays": pad_count}


def inspect_meshes(
    scene: Scene, camera: Obj, direction: Vector, role: int, world: World
) -> Record:
    chart = ARM_LOCATORS if role == 6 else LOCATORS
    z = ARM_Z + 16 if role == 6 else FLOOR_Z + 13 if role == 7 else DECK_Z + 13
    marks = {
        f"locator_{i}": marker(
            scene, camera, direction, (x, y, z), f"Frame bolt {i} center"
        )
        for i, (x, y) in enumerate(chart)
    }
    if role == 6:
        marks["arm_pivot"] = marker(
            scene, camera, direction, (0, 0, ARM_Z + 72), "Arm pivot center"
        )
        marks["arm_tip"] = marker(
            scene,
            camera,
            direction,
            (world.arm_radius, 0, ARM_Z + 72),
            "Arm tip center",
        )
        return {"marks_px": marks}
    if role == 7:
        marks.update(
            {
                f"pad_{letter}": marker(
                    scene,
                    camera,
                    direction,
                    (x, y, FLOOR_Z + 23.5),
                    f"Pad {letter} center",
                )
                for letter, (x, y) in zip("ABCD", world.pads, strict=True)
            }
        )
        return {"marks_px": marks, **clearances(world)}
    if role == 2:
        marks.update(
            {
                f"stop_{i}": marker(
                    scene, camera, direction, (x, y, DECK_Z + 33), f"Detent {i} center"
                )
                for i, (x, y) in enumerate(STOPS)
            }
        )
        return {
            "marks_px": marks,
            "open_route_samples": open_guide_count(scene, direction, world),
            **clearances(world),
        }

    state = world.occupancies[0 if role == 1 else role - 2]
    for stop in sorted(state):
        name = f"Carrier {stop} crown"
        marks[f"carrier_{stop}"] = marker(
            scene, camera, direction, (*STOPS[stop], 1279), name
        )
    if role == 1:
        sx, sy = STOPS[state[0]]
        marker(
            scene,
            camera,
            direction,
            (sx + 42, sy, 1269),
            f"Carrier {state[0]} orange removal band",
        )
    return {"marks_px": marks, **hidden_surfaces(scene, direction, world)}


def exhibit(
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
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.exposure = 0
    scene.cycles.diffuse_bounces = 0
    scene.cycles.max_bounces = 2
    scene.cycles.use_denoising = False
    scene.cycles.seed = 477
    scene.render.image_settings.color_mode = "RGB"
    lighting(scene)
    gray = request.stage == "prototype"
    mats = f.palette(gray)
    f.gallery(mats, detailed=not gray, clutter=request.extra_clutter)
    mutable: list[Obj] = []

    def prepare(capture: Capture) -> Scene:
        nonlocal mutable
        role, name = decode(capture.view.id, capture.variant)
        for obj in mutable:
            bpy.data.objects.remove(obj, do_unlink=True)
        old = set(scene.objects)
        f.assemble(role, WORLDS[name], mats)
        mutable = [obj for obj in scene.objects if obj not in old]
        scene.render.resolution_x, scene.render.resolution_y = (
            ARM_SIZE if role == 6 else FILM_SIZE
        )
        return scene

    def inspect_capture(state: Scene, camera: Obj, capture: Capture) -> Record:
        role, name = decode(capture.view.id, capture.variant)
        world = WORLDS[name]
        direction = camera_transform(camera, FILMS[role])
        return {
            "role": role,
            "state": name,
            "native_size": [state.render.resolution_x, state.render.resolution_y],
            "fitted_camera_width_m": camera.data.ortho_scale,
            **inspect_meshes(state, camera, direction, role, world),
        }

    def finish_pool(output: Path, captures: list[RenderedCapture]) -> Record:
        return {
            "case_id": "rail_demonstrator",
            "stage": request.stage,
            "extra_clutter": request.extra_clutter,
            "authored_layout": layout,
            "captures": [
                {
                    "view": item.capture.view.id,
                    "variant": item.capture.variant,
                    "path": item.capture.relative_path.as_posix(),
                    "sha256": item.sha256,
                    "camera": item.camera,
                    "findings": item.findings,
                }
                for item in captures
            ],
        }

    return CaptureSession(
        prepare, inspect_capture=inspect_capture, finish_pool=finish_pool
    )
