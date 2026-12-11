"""Render and inspect the original courtyard and detached cabinet shots."""

from math import radians
from pathlib import Path

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Matrix, Vector

from spatial_benchmark.blender import geometry as g
from spatial_benchmark.blender.objects import cylinder
from spatial_benchmark.dataset.authoring.spec import (
    Capture,
    CaptureSession,
    Record,
    RenderedCapture,
    RenderRequest,
)
from spatial_benchmark.dataset.case import RenderPreset
from spatial_benchmark.dataset.cases.case_030_courtyard_plinth import assets
from spatial_benchmark.dataset.cases.case_030_courtyard_plinth.layout import (
    LAYOUT,
    LETTERS,
    SHADE,
    STATE_NAMES,
    WORLDS,
    answer,
    body_y,
    former_pads,
    source_for_view,
    state_for_view,
    station,
    targets,
)

Obj = bpy.types.Object
Scene = bpy.types.Scene
Point = tuple[float, float, float]
PADS = LAYOUT["plinth"]["pads"]
LOWER_Z = LAYOUT["plinth"]["lower_z"] / 1000
HEIGHT = LAYOUT["plinth"]["height"] / 1000
EYE_Z = LAYOUT["viewing_height"] / 1000
TARGET_RADIUS = LAYOUT["target_radius"] / 1000


def orthographic(name: str, original: int) -> Obj:
    spec = LAYOUT["camera_pool"][str(original)]
    eye = Vector(spec["eye"])
    back = (eye - Vector(spec["aim"])).normalized()
    axis = Vector((-1, 0, 0) if original == 1 else (1, 0, 0))
    right = (axis - axis.dot(back) * back).normalized()
    up = back.cross(right).normalized()
    matrix = Matrix((right, up, back)).transposed() @ Matrix.Rotation(
        radians(spec["roll_deg"]), 3, "Z"
    )
    camera = bpy.data.objects.new(name, bpy.data.cameras.new(name))
    bpy.context.collection.objects.link(camera)
    camera.location = eye
    camera.rotation_euler = matrix.to_euler()
    camera.data.type = "ORTHO"
    camera.data.ortho_scale = spec["ortho_width"]
    return camera


def at(point: tuple[int, int], height: float = 0) -> Point:
    return point[0] / 1000, point[1] / 1000, height


def parent_local(obj: Obj, root: Obj) -> Obj:
    obj.parent = root
    return obj


def cabinet(
    mats: dict[str, bpy.types.Material], trimmed: bool
) -> tuple[Obj, Obj, list[Obj]]:
    root = bpy.data.objects.new("Tipped cabinet rigid frame", None)
    bpy.context.collection.objects.link(root)
    root.rotation_euler.x = radians(90)
    y0, y1 = [v / 1000 for v in body_y("base", old=False)]
    face = assets.box(
        "Opaque plinth body",
        (0, (y0 + y1) / 2, (LOWER_Z + HEIGHT) / 2),
        (0.90, y1 - y0, HEIGHT - LOWER_Z),
        mats["cabinet"],
    )
    parent_local(face, root)
    trim = [
        parent_local(
            assets.box(
                "Lower square metal frame",
                (0, (y0 + y1) / 2, LOWER_Z - 0.001),
                (0.898, y1 - y0 - 0.002, 0.008),
                mats["dark"],
                0.003,
            ),
            root,
        ),
        parent_local(
            assets.box(
                "Wood underside inset",
                (0, (y0 + y1) / 2, LOWER_Z + 0.001),
                (0.837, y1 - y0 - 0.053, 0.013),
                mats["wood"],
                0.004,
            ),
            root,
        ),
    ]
    for x in (-0.30, 0.29):
        parent_local(
            assets.box(
                "Underbody support rail",
                (x, 0, 0.040),
                (0.125, 0.622, 0.031),
                mats["zinc"],
                0.008,
            ),
            root,
        )
    for pad in PADS:
        name = pad["shape"]
        location = at(tuple(pad["center"]), 0.014)
        width, depth = (v / 1000 for v in pad["size"])
        if "circle" in name:
            support = cylinder(
                f"Shoe {name}", location, width / 2, 0.028, mats["rubber"]
            )
            lower = cylinder(
                f"Shoe ferrule {name}",
                (location[0], location[1], 0.029),
                width / 2 + 0.004,
                0.012,
                mats["zinc"],
            )
            parent_local(lower, root)
        else:
            support = assets.box(
                f"Shoe {name}", location, (width, depth, 0.028), mats["rubber"], 0.003
            )
        parent_local(support, root)
    assets.box("Service paving", (12, -0.70, -0.05), (4.5, 4.4, 0.1), mats["stone2"])
    assets.box(
        "Storage alcove limestone wall",
        (12, -1.95, 1.10),
        (4.5, 0.28, 2.20),
        mats["sandstone"],
        0.018,
    )
    for x in (11.68, 12.32):
        assets.box(
            "Cabinet support trestle",
            (x, -0.72, 0.174),
            (0.12, 1.55, 0.345),
            mats["wood"],
            0.008,
        )
        assets.box(
            "Dark padded saddle",
            (x, -0.73, 0.359),
            (0.15, 1.51, 0.041),
            mats["rubber"],
            0.006,
        )
    if trimmed:
        assets.box(
            "Closed service crate",
            (11.08, -1.23, 0.24),
            (0.42, 0.42, 0.48),
            mats["wood"],
            0.012,
        )
        assets.box(
            "Small folded blanket",
            (12.82, -0.88, 0.22),
            (0.32, 0.29, 0.44),
            mats["dark"],
            0.018,
        )
    return root, face, trim


def marks(mats: dict[str, bpy.types.Material]) -> dict[str, tuple[Obj, Obj]]:
    traces = {}
    for pad in PADS:
        name = pad["shape"]
        w, h = (v / 1000 for v in pad["size"])
        p = at(tuple(pad["center"]), 0.001)
        circle = "circle" in name
        outer = assets.planar_shape(
            f"Impression rim {name}", p, (w, h), mats["pad_trace"], circle
        )
        inner = assets.planar_shape(
            f"Impression center {name}",
            (p[0], p[1], 0.002),
            (w - 0.011, h - 0.011),
            mats["dust"],
            circle,
        )
        for obj in (outer, inner):
            assets.no_secondary(obj)
        traces[name] = (outer, inner)
    return traces


def eye_socket(mats: dict[str, bpy.types.Material]) -> list[Obj]:
    x, y, _ = at(station("base"))
    geometry = [
        assets.box(
            "Flush bronze observation base",
            (x, y, 0.011),
            (0.364, 0.34, 0.019),
            mats["yellow"],
            0.007,
        ),
        cylinder("Ground observation boss", (x, y, 0.023), 0.067, 0.011, mats["zinc"]),
        cylinder("Round black eye socket", (x, y, 0.030), 0.038, 0.004, mats["socket"]),
    ]
    for dx in (-0.138, 0.138):
        for dy in (-0.125, 0.125):
            geometry.append(
                cylinder(
                    "Socket flange fixing",
                    (x + dx, y + dy, 0.021),
                    0.010,
                    0.004,
                    mats["dark"],
                )
            )
    for obj in geometry:
        assets.no_secondary(obj)
    return geometry


def rail(mats: dict[str, bpy.types.Material]) -> tuple[dict[str, Obj], dict[str, Obj]]:
    heads, feet = {}, {}
    assets.box(
        "Continuous horizontal survey rail",
        (3.05, 0, 0.68),
        (0.084, 8.16, 0.072),
        mats["dark"],
        0.008,
    )
    assets.box(
        "Rail back groove", (3.111, 0, 0.68), (0.032, 8.16, 0.088), mats["zinc"], 0.006
    )
    for letter, color in zip(LETTERS, SHADE, strict=True):
        x, y, _ = at(targets("base")[letter])
        foot = cylinder(
            f"Survey station foot {letter}", (x, y, 0.021), 0.115, 0.041, mats["dark"]
        )
        cylinder(
            f"Survey station base rim {letter}",
            (x, y, 0.043),
            0.096,
            0.008,
            mats["zinc"],
        )
        cylinder(
            f"Vertical survey upright {letter}",
            (x, y, 0.483),
            0.025,
            0.875,
            mats["dark"],
        )
        cylinder(f"Head collar {letter}", (x, y, 0.934), 0.040, 0.035, mats["zinc"])
        head = assets.sphere(
            f"Target head {letter}", (x, y, EYE_Z), TARGET_RADIUS, mats[color]
        )
        assets.no_secondary(head)
        heads[letter], feet[letter] = head, foot
    return heads, feet


def pixel(scene: Scene, camera: Obj, point: Point | Vector) -> list[float]:
    ndc = world_to_camera_view(scene, camera, Vector(point))
    u, v = scene.render.resolution_x * ndc.x, scene.render.resolution_y * (1 - ndc.y)
    return [round(u, 5), round(v, 5)]


def supports(
    scene: Scene, camera: Obj, points: dict[str, Point | Vector]
) -> dict[str, str]:
    back = camera.matrix_world.to_3x3().col[2].normalized()
    deps = bpy.context.evaluated_depsgraph_get()
    result = {}
    for name, point in points.items():
        hit = scene.ray_cast(deps, Vector(point) + back * 7, -back, distance=9)
        result[name] = hit[4].name if hit[0] else "nothing"
    return result


def frustum_guard(scene: Scene, camera: Obj, objs: list[Obj]) -> float:
    if not objs:
        return 0
    bounds = [
        pixel(scene, camera, obj.matrix_world @ Vector(corner))
        for obj in objs
        for corner in obj.bound_box
    ]
    return round(
        max(
            -max(p[0] for p in bounds),
            -max(p[1] for p in bounds),
            min(p[0] for p in bounds) - scene.render.resolution_x,
            min(p[1] for p in bounds) - scene.render.resolution_y,
        ),
        3,
    )


def read_world(
    scene: Scene,
    camera: Obj,
    capture: Capture,
    root: Obj,
    face: Obj,
    trace: dict[str, tuple[Obj, Obj]],
    socket: list[Obj],
    heads: dict[str, Obj],
    feet: dict[str, Obj],
) -> Record:
    view = source_for_view(capture.view.id)
    state = state_for_view(capture.view.id, capture.variant)
    result = {
        "view": view,
        "state": state,
        "size_px": [scene.render.resolution_x, scene.render.resolution_y],
        "ortho_width": camera.data.ortho_scale,
    }
    if view == 1:
        to_old = root.matrix_world.inverted()
        local = [
            to_old @ (face.matrix_world @ Vector(corner)) for corner in face.bound_box
        ]
        local_mm = [sorted({round(v[axis] * 1000) for v in local}) for axis in range(3)]
        corners = [
            (local_mm[0][i] / 1000, local_mm[1][j] / 1000, LOWER_Z)
            for i, j in ((0, 0), (1, 0), (1, 1), (0, 1))
        ]
        boundary = {
            str(i): root.matrix_world @ Vector(point) for i, point in enumerate(corners)
        }
        shoes = {
            pad["shape"]: root.matrix_world @ Vector(at(tuple(pad["center"])))
            for pad in PADS
        }
        p = root.matrix_world @ Vector(
            (0, sum(body_y(state, old=False)) / 2000, LOWER_Z)
        )
        center_wall = supports(scene, camera, {"body_center": p})["body_center"]
        # Cast the four original-height rays against the evaluated cabinet mesh in
        # the same rigid frame, after undoing the authored former upright yaw.
        inverse = face.matrix_world.inverted()
        sign = -1 if WORLDS[state]["yaw_180"] else 1

        def local_at(p: tuple[int, int]) -> Vector:
            return inverse @ (
                root.matrix_world @ Vector(at((sign * p[0], sign * p[1]), EYE_Z))
            )

        start = local_at(station(state))
        ray_hits = {}
        for letter, target in targets(state).items():
            delta = local_at(target) - start
            ray_hits[letter] = face.ray_cast(
                start, delta.normalized(), distance=delta.length
            )[0]
        return result | {
            "wall_bounds_mm": local_mm,
            "wall_face_material": face.active_material.name,
            "shaft_hit": center_wall,
            "old_ray_hits": ray_hits,
            "shoe_pixels": {key: pixel(scene, camera, p) for key, p in shoes.items()},
            "shoe_hits": supports(scene, camera, shoes),
            "outline_px": [pixel(scene, camera, p) for p in boundary.values()],
            "shoe_to_outline_px": max(
                abs(a - b)
                for point in corners
                for a, b in zip(
                    pixel(scene, camera, root.matrix_world @ Vector(point)),
                    pixel(
                        scene,
                        camera,
                        root.matrix_world @ Vector((point[0], point[1], 0)),
                    ),
                    strict=True,
                )
            ),
        }

    relevant = {2: ["traces"], 3: ["station"], 4: ["targets"]}[view]
    kinds = {
        "traces": [o for group in trace.values() for o in group],
        "station": socket,
        "targets": list(heads.values()) + list(feet.values()),
    }
    result["excluded"] = {
        key: frustum_guard(scene, camera, objects)
        for key, objects in kinds.items()
        if key not in relevant
    }
    if view == 2:
        points = {
            shape: at(point, 0.003) for shape, point in former_pads(state).items()
        }
    elif view == 3:
        points = {"eye": at(station(state), 0.032)}
    else:
        points = {letter: tuple(o.location) for letter, o in heads.items()}
    result["feature_px"] = {name: pixel(scene, camera, p) for name, p in points.items()}
    result["feature_hits"] = supports(scene, camera, points)
    if view != 4:
        result["mark_to_ground_px"] = max(
            abs(a - b)
            for point in points.values()
            for a, b in zip(
                pixel(scene, camera, point),
                pixel(scene, camera, (*point[:2], 0)),
                strict=True,
            )
        )
    if view == 4:
        result["target_feet_px"] = {
            name: pixel(scene, camera, (*tuple(o.location)[:2], 0.047))
            for name, o in feet.items()
        }
        result["base_to_ground_px"] = max(
            abs(a - b)
            for foot in feet.values()
            for a, b in zip(
                pixel(scene, camera, (*tuple(foot.location)[:2], 0.047)),
                pixel(scene, camera, (*tuple(foot.location)[:2], 0)),
                strict=True,
            )
        )
        result["target_materials"] = {
            letter: head.active_material.name for letter, head in heads.items()
        }
        result["target_elevations_mm"] = {
            letter: round(obj.location.z * 1000) for letter, obj in heads.items()
        }
    return result


def courtyard(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    scene = g.scene()
    g.configure_render(
        scene, preset.width, preset.height, preset.threads, preset.samples
    )
    scene.render.image_settings.color_mode = "RGB"
    scene.world.use_nodes = True
    light = scene.world.node_tree.nodes.get("Background")
    light.inputs["Color"].default_value = (0.76, 0.83, 0.93, 1)
    light.inputs["Strength"].default_value = 0.59
    scene.cycles.max_bounces = 3
    assets.sunlight()
    mats = assets.materials(request.stage != "prototype")
    assets.courtyard_floor(mats)
    if request.extra_clutter:
        assets.dress_court(mats)
    traces = marks(mats)
    socket = eye_socket(mats)
    heads, feet = rail(mats)
    before_tip = set(scene.objects)
    root, face, trim = cabinet(mats, request.extra_clutter)
    tip = set(scene.objects) - before_tip
    court = {o for o in before_tip if o.type == "MESH"}
    init_socket = [tuple(o.location) for o in socket]

    def prepare(capture: Capture) -> Scene:
        view = source_for_view(capture.view.id)
        state = state_for_view(capture.view.id, capture.variant)
        scene.render.resolution_x, scene.render.resolution_y = LAYOUT["camera_pool"][
            str(view)
        ]["size"]
        if scene.objects.get(capture.view.name) is None:
            orthographic(capture.view.name, view)
        for obj in court:
            obj.hide_render = view == 1
            obj.hide_set(view == 1)
        for obj in tip:
            obj.hide_render = view != 1
            obj.hide_set(view != 1)

        y0, y1 = (v / 1000 for v in body_y(state, old=False))
        root.location = (12, 0, 0.38 - y0)
        face.location.y = (y0 + y1) / 2
        for obj in trim:
            obj.location.y = face.location.y
        for name, (outer, inner) in traces.items():
            yx = former_pads(state)[name]
            outer.location.x, outer.location.y = (v / 1000 for v in yx)
            inner.location.x, inner.location.y = outer.location.x, outer.location.y
        for obj, old in zip(socket, init_socket, strict=True):
            obj.location.y = old[1] + station(state)[1] / 1000
        heads["C"].data.materials[0] = mats[
            "green" if WORLDS[state]["target_swap"] else "red"
        ]
        heads["D"].data.materials[0] = mats[
            "red" if WORLDS[state]["target_swap"] else "green"
        ]
        return scene

    def inspect(current: Scene, camera: Obj, capture: Capture) -> Record:
        return read_world(
            current, camera, capture, root, face, traces, socket, heads, feet
        )

    def finish(output: Path, rendered: list[RenderedCapture]) -> Record:
        return {
            "authored_layout": layout,
            "stage": request.stage,
            "extra_clutter": request.extra_clutter,
            "answers": {key: answer(key) for key in STATE_NAMES},
            "captures": [
                {
                    "variant": item.capture.variant,
                    "view": item.capture.view.id,
                    "path": item.capture.relative_path.as_posix(),
                    "sha256": item.sha256,
                    "camera": item.camera,
                    "findings": item.findings,
                }
                for item in rendered
            ],
        }

    return CaptureSession(prepare, inspect_capture=inspect, finish_pool=finish)
