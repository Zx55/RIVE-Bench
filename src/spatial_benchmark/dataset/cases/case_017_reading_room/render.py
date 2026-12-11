"""Render the staged reading room and record native geometric witnesses."""

from itertools import product
from math import hypot, radians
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
    RenderRequest,
    RenderedCapture,
)
from spatial_benchmark.dataset.case import RenderPreset
from spatial_benchmark.dataset.cases.case_017_reading_room import fixtures as f
from spatial_benchmark.dataset.cases.case_017_reading_room.layout import (
    BODY_HALF,
    BOLT_HALF,
    BOLT_Z,
    FILMS,
    FLOOR_STUDS,
    ROOM_CENTERS,
    RUNNER_Y,
    SIZE,
    TOY_BASE_Z,
    TRANSFER_Y,
    WORLDS,
    Point,
    Pose,
    World,
    geometry,
    meters,
    role_world,
)

Scene = bpy.types.Scene
Object = bpy.types.Object


def scene_for(
    role: int, world: World, request: RenderRequest, preset: RenderPreset
) -> Scene:
    scene = g.scene()
    film = FILMS[role]
    g.configure_render(
        scene, SIZE[0], film.height, preset.threads, request.samples or preset.samples
    )
    scene.render.image_settings.color_mode = "RGB"
    scene.view_settings.view_transform = "Standard"
    scene.cycles.diffuse_bounces = 0
    scene.cycles.glossy_bounces = 0
    scene.cycles.max_bounces = 2
    scene.cycles.seed = 82
    scene.world.use_nodes = True
    background = scene.world.node_tree.nodes.get("Background")
    background.inputs["Color"].default_value = (0.97, 0.96, 0.91, 1)
    background.inputs["Strength"].default_value = 0.45
    area((0.5, 1.9, 5.4), 8.0, 930)
    area((-2.4, 1.4, 3.6), 5.5, 235)

    palette = f.palette(request.stage == "prototype")
    if role == 1:
        f.preparation(palette, world.toy, request.extra_clutter)
        return scene
    f.library(palette, world)
    if request.extra_clutter:
        f.library_clutter(palette)
    if role == 2:
        x = ROOM_CENTERS[world.branch][0]
        f.chest("Transfer chest", Pose((x, TRANSFER_Y), 1), palette, world.toy)
    if role == 3:
        for index, pose in enumerate(world.poses()):
            f.chest(
                f"Settled chest {index}",
                pose,
                palette,
                world.toy if index == world.branch else None,
            )
    return scene


def project(scene: Scene, camera: Object, point: Point) -> list[float]:
    uv = world_to_camera_view(scene, camera, Vector(meters(point)))
    return [
        round(uv.x * scene.render.resolution_x, 6),
        round((1 - uv.y) * scene.render.resolution_y, 6),
    ]


def first_hit(scene: Scene, camera: Object, point: Point) -> str:
    world = Vector(meters(point))
    direction = camera.matrix_world.to_quaternion() @ Vector((0, 0, -1))
    start = world - direction * (world - camera.location).dot(direction)
    hit, _, _, _, obj, _ = scene.ray_cast(
        bpy.context.evaluated_depsgraph_get(), start, direction
    )
    return obj.name if hit else ""


def witness(scene: Scene, camera: Object, point: Point, name: str) -> list[float]:
    x, y = project(scene, camera, point)
    if not (
        4 < x < scene.render.resolution_x - 4 and 4 < y < scene.render.resolution_y - 4
    ):
        raise ValueError(f"Expected {name} outside the admitted capture at {(x, y)}.")
    actual = first_hit(scene, camera, point)
    if actual != name:
        raise ValueError(f"Expected {name} at {(x, y)}, encountered {actual}.")
    return [x, y]


def hardware(scene: Scene, camera: Object, name: str, pose: Pose) -> Record:
    corners = []
    for i, (x, y) in enumerate(
        product((-BOLT_HALF[0], BOLT_HALF[0]), (-BOLT_HALF[1], BOLT_HALF[1]))
    ):
        corners.append(
            witness(scene, camera, (*pose.put((x, y)), BOLT_Z), f"{name} rim screw {i}")
        )
    strap = witness(scene, camera, (*pose.put((0, -423)), 571), f"{name} front strap")
    return {"rim_centers_px": corners, "strap_center_px": strap}


def positive_panel_witnesses(scene: Scene, camera: Object, world: World) -> Record:
    result = {}
    for panel in world.panels():
        left, right, near, far = panel.bounds
        corners = []
        for x, y in product((left + 12, right - 12), (near + 12, far - 12)):
            corners.append(
                witness(scene, camera, (x, y, 7), f"Floor panel {panel.name}")
            )
        result[panel.name] = corners
    return result


def negative_panel_guard(
    scene: Scene, camera: Object, world: World, role: int
) -> float:
    minimum = float("inf")
    for panel in world.panels():
        left, right, near, far = panel.bounds
        if role == 2:
            bottom = max(
                project(scene, camera, p)[1]
                for p in product((left, right), (near, far), (0, 9))
            )
            minimum = min(minimum, -bottom)
            continue

        index = int(panel.center[0] > 0)
        cx, cy = ROOM_CENTERS[index]
        hx, hy = BODY_HALF
        inside = min(left - cx + hx, cx + hx - right, near - cy + hy, cy + hy - far)
        minimum = min(minimum, inside)
        for x, y in product((left, right), (near, far)):
            if not first_hit(scene, camera, (x, y, 9)).startswith(
                f"Settled chest {index}"
            ):
                raise ValueError(
                    "A parked chest exposed its floor panel's enclosing corner."
                )
    if minimum < 8:
        raise ValueError(f"Weak floor panel guard ({minimum}) in case role {role}.")
    return round(minimum, 6)


def floor_stud_witnesses(scene: Scene, camera: Object) -> list[list[float]]:
    return [
        witness(scene, camera, (*point, 2), f"Fixed floor inlay {index}")
        for index, (point, _) in enumerate(FLOOR_STUDS)
    ]


def cloth_witnesses(scene: Scene, camera: Object, role: int) -> list[list[float]]:
    y = 345 if role == 2 else RUNNER_Y[0] + 255
    return [
        witness(scene, camera, (x + 173, y, 5.0), f"Patterned runner {index}")
        for index, (x, _y) in enumerate(ROOM_CENTERS)
    ]


def covered_target(
    scene: Scene, camera: Object, pose: Pose, toy: tuple[float, float], name: str
) -> bool:
    x, y = pose.put(toy)
    hit = first_hit(scene, camera, (x, y, TOY_BASE_Z + 2))
    if not (
        hit.startswith(name)
        and any(piece in hit for piece in ("closed opaque lid", "upholstered top"))
    ):
        raise ValueError(f"The closed toy ray first hits {hit}.")
    return True


def findings(scene: Scene, camera: Object, role: int, name: str) -> Record:
    world = WORLDS[name]
    result = {"role": role, "world": name, "answer": world.verdict()}
    if role == 1:
        geometry = hardware(scene, camera, "Open chest", Pose((0, 0), 1))
        geometry["toy_base_center_px"] = witness(
            scene, camera, (*world.toy, TOY_BASE_Z + 2), "Open chest round base center"
        )
        return result | {"open": geometry}
    if role == 2:
        anchor_x = ROOM_CENTERS[world.branch][0]
        pose = Pose((anchor_x, TRANSFER_Y), 1)
        return result | {
            "transfer": hardware(scene, camera, "Transfer chest", pose),
            "runner_faces_px": cloth_witnesses(scene, camera, role),
            "complete_panel_crop_margin_px": negative_panel_guard(
                scene, camera, world, role
            ),
            "toy_under_lid": covered_target(
                scene, camera, pose, world.toy, "Transfer chest"
            ),
        }

    result |= {"floor_studs_px": floor_stud_witnesses(scene, camera)}
    if role == 3:
        return result | {
            "parked": [
                hardware(scene, camera, f"Settled chest {index}", pose)
                for index, pose in enumerate(world.poses())
            ],
            "runner_faces_px": cloth_witnesses(scene, camera, role),
            "complete_panel_cover_margin_mm": negative_panel_guard(
                scene, camera, world, role
            ),
            "toy_under_lid": covered_target(
                scene,
                camera,
                world.poses()[world.branch],
                world.toy,
                f"Settled chest {world.branch}",
            ),
        }
    return result | {
        "panel_surface_witnesses_px": positive_panel_witnesses(scene, camera, world)
    }


def physical_clearances() -> Record:
    # The chests move in the open lanes. Rotation is completed in the
    # wider access area and the final straight approach preserves heading.
    hx, hy = BODY_HALF
    radius = hypot(hx, hy)
    guards = {
        "turn_clear_of_alcove_divider_mm": 2090 - TRANSFER_Y - radius,
        "turn_clear_of_inner_door_post_mm": 3040 - 315 / 2 - (1780 + radius),
        "parked_clear_of_side_walls_mm": 3521 - (1780 + hx),
        "parked_clear_of_bookshelf_mm": 3400 - (2670 + hy),
        "parked_clear_of_divider_mm": 1780 - hx - 225,
        "toy_head_clear_of_closed_lid_mm": 520 - 482,
        "toy_base_supported_above_organizer_mm": 357 - (TOY_BASE_Z - 18),
    }
    if min(guards.values()) <= 0:
        raise ValueError(f"Invalid placement, clipping or transfer corridor: {guards}.")
    return guards


def room(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    if layout != geometry():
        raise ValueError("The requested scene differs from the authored reading room.")
    guards = physical_clearances()

    def prepare(capture: Capture) -> Scene:
        role, name = role_world(capture.variant, capture.view.id)
        return scene_for(role, WORLDS[name], request, preset)

    def inspect(scene: Scene, camera: Object, capture: Capture) -> Record:
        role, name = role_world(capture.variant, capture.view.id)
        film = FILMS[role]
        camera.data.type = "ORTHO"
        camera.data.ortho_scale = SIZE[0] / (film.scale * 1000)
        camera.rotation_euler = (radians(film.tilt), 0, radians(film.yaw))
        bpy.context.view_layer.update()
        return findings(scene, camera, role, name)

    def finish(_output: Path, rows: list[RenderedCapture]) -> Record:
        return {
            "stage": request.stage,
            "authored_layout": layout,
            "physical_clearances": guards,
            "captures": [
                {
                    "variant": row.capture.variant,
                    "view": row.capture.view.id,
                    "path": row.capture.relative_path.as_posix(),
                    "sha256": row.sha256,
                    "camera": row.camera,
                    "findings": row.findings,
                }
                for row in rows
            ],
        }

    return CaptureSession(prepare, inspect, finish_pool=finish)
