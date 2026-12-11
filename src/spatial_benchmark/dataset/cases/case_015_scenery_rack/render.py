"""Build the scenery stage and inspect its evaluated contour and frustum margins."""

from math import atan2, pi
from pathlib import Path
from collections.abc import Iterable

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

from spatial_benchmark.blender import geometry as g
from spatial_benchmark.blender.objects import area, cube
from spatial_benchmark.dataset.authoring.spec import (
    Capture,
    CaptureSession,
    Record,
    RenderedCapture,
    RenderRequest,
)
from spatial_benchmark.dataset.case import Point, RenderPreset
from spatial_benchmark.dataset.cases.case_015_scenery_rack.layout import (
    FLATS,
    LAYOUT,
    PITCH,
    STATES,
    answer,
    camera as camera_geometry,
    capture_state,
    directions,
)

Obj, Scene, Material = bpy.types.Object, bpy.types.Scene, bpy.types.Material
RGB = tuple[float, float, float]
DECK = LAYOUT["stage_deck_z"] / 1000
EDGE = LAYOUT["stage_edge_y"] / 1000
TOE = LAYOUT["audience_toe_board_top_z"] / 1000
THICKNESS = LAYOUT["flat_depth"] / 1000


def block(name: str, low: Point, high: Point, mat: Material, bevel: float = 0) -> Obj:
    center = tuple((a + b) / 2 for a, b in zip(low, high))
    size = tuple(b - a for a, b in zip(low, high))
    return cube(name, center, size, mat, bevel)


def no_secondary_rays(obj: Obj) -> None:
    obj.visible_shadow = False
    obj.visible_diffuse = False
    obj.visible_glossy = False
    obj.visible_transmission = False
    obj.visible_volume_scatter = False


def paint(name: str, color: RGB, dressed: bool, grain: Point) -> Material:
    mat = g.material(name, color, shader="diffuse")
    if not dressed:
        return mat

    tree = mat.node_tree
    surface = tree.nodes.get("Diffuse BSDF")
    noise = tree.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 1
    noise.inputs["Detail"].default_value = 3
    coords = tree.nodes.new("ShaderNodeTexCoord")
    mapping = tree.nodes.new("ShaderNodeVectorMath")
    mapping.operation = "MULTIPLY"
    mapping.inputs[1].default_value = grain
    tree.links.new(coords.outputs["Generated"], mapping.inputs[0])
    tree.links.new(mapping.outputs[0], noise.inputs["Vector"])

    tint = tree.nodes.new("ShaderNodeValToRGB")
    tint.color_ramp.elements[0].color = (*(0.65 * v for v in color), 1)
    tint.color_ramp.elements[1].color = (*(1.25 * v for v in color), 1)
    tree.links.new(noise.outputs["Fac"], tint.inputs[0])
    tree.links.new(tint.outputs["Color"], surface.inputs["Color"])
    bump = tree.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.21
    bump.inputs["Distance"].default_value = 0.003
    tree.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    tree.links.new(bump.outputs["Normal"], surface.inputs["Normal"])
    return mat


def cylinder(
    name: str, at: Point, radius: float, depth: float, mat: Material, front: bool
) -> Obj:
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=32,
        radius=radius,
        depth=depth,
        location=at,
        rotation=(pi / 2, 0, 0) if front else (0, 0, 0),
    )
    obj = bpy.context.object
    obj.name = name
    obj.data.materials.append(mat)
    return obj


def floor(
    scene: Scene, mats: dict[str, Material], dressed: bool
) -> tuple[Obj, list[Obj]]:
    block("Audience floor", (-11, -16, -0.21), (11, EDGE, -0.01), mats["black"])
    block(
        "Raised stage deck substrate",
        (-9, EDGE, 0),
        (8, 6, DECK - 0.016),
        mats["black"],
    )
    if dressed:
        for i in range(-30, 34):
            x = i * 0.215
            block(
                f"Ebony tongue-and-groove plank {i}",
                (x, EDGE, DECK - 0.025),
                (x + 0.213, 6, DECK),
                mats[f"deck-{i % 4}"],
                0.0008,
            )
    else:
        block("Stage deck", (-8, EDGE, DECK - 0.025), (8, 6, DECK), mats["deck-2"])

    toe = block(
        "Continuous oak stage toe board",
        (-8, EDGE, 0),
        (8, EDGE + 0.080, TOE),
        mats["oak"],
        0.003,
    )
    block(
        "Continuous pale edge inlay",
        (-8, EDGE - 0.002, TOE - 0.015),
        (8, EDGE + 0.010, TOE - 0.003),
        mats["inlay"],
    )
    block(
        "Toe-board inlay return",
        (-8, EDGE + 0.004, TOE),
        (8, EDGE + 0.017, TOE + 0.002),
        mats["inlay"],
    )
    if dressed:
        for i in range(-15, 26):
            x = i * 0.29 + 0.030
            cylinder(
                "Flush toe-board screw",
                (x, EDGE - 0.002, TOE - 0.043),
                0.008,
                0.004,
                mats["iron"],
                True,
            )
            cylinder(
                "Top toe-board screw",
                (x, EDGE + 0.042, TOE + 0.001),
                0.007,
                0.004,
                mats["iron"],
                False,
            )

    rails = []
    end = LAYOUT["tracks_end_x"] / 1000
    for slot in LAYOUT["available_tracks"]:
        y = slot * PITCH / 1000
        rails.append(
            block(
                "Runner channel",
                (-4.15, y - 0.028, DECK),
                (end + 0.045, y + 0.028, DECK + 0.006),
                mats["iron"],
            )
        )
        for side in (-1, 1):
            pos = y + side * 0.018
            rails.append(
                block(
                    "Runner lip",
                    (-4.15, pos - 0.004, DECK + 0.006),
                    (end, pos + 0.004, DECK + 0.017),
                    mats["steel"],
                    0.001,
                )
            )
        rails.append(
            block(
                "Runner end stop",
                (end - 0.015, y - 0.032, DECK + 0.004),
                (end + 0.047, y + 0.032, DECK + 0.030),
                mats["iron"],
                0.003,
            )
        )
    return toe, rails


def surroundings(mats: dict[str, Material], extra: bool) -> list[Obj]:
    block("Black-box theatre wall", (-10, 3.78, 0), (10, 4.12, 5.5), mats["curtain"])
    for i in range(-34, 32):
        x = i * 0.175
        block(
            "Curtain pleat",
            (x, 3.68, 0.15),
            (x + 0.098, 3.82, 4.7),
            mats["curtain"],
            0.041,
        )
    if not extra:
        return []

    objects = [
        block(
            "Optional folded canvas",
            (6.20, 0.94, DECK),
            (6.48, 1.39, DECK + 0.15),
            mats["canvas"],
            0.032,
        ),
        block(
            "Optional seam on canvas",
            (6.24, 1.10, DECK + 0.144),
            (6.44, 1.12, DECK + 0.154),
            mats["cloth"],
            0.003,
        ),
        block(
            "Optional key case",
            (5.60, 1.46, DECK),
            (5.92, 1.69, DECK + 0.065),
            mats["black"],
            0.009,
        ),
        block(
            "Optional key-case catch",
            (5.81, 1.46, DECK + 0.035),
            (5.88, 1.48, DECK + 0.057),
            mats["steel"],
            0.003,
        ),
    ]
    for obj in objects:
        no_secondary_rays(obj)
    return objects


def flat(name: str, mats: dict[str, Material]) -> list[Obj]:
    spec = LAYOUT["flats"][name]
    left, right = (edge / 1000 for edge in spec["span_x"])
    bottom, top = (edge / 1000 for edge in spec["span_z"])
    y = LAYOUT["flat_face_y_offset"] / 1000
    parts = [
        block(
            f"{name} opaque lauan slab",
            (left, y, bottom),
            (right, y + THICKNESS, top),
            mats[name],
            0.002,
        )
    ]
    for x in (left + 0.006, right - 0.029):
        parts.append(
            block(
                f"{name} edge stile",
                (x, y - 0.005, bottom + 0.003),
                (x + 0.023, y + 0.006, top - 0.003),
                mats[f"{name}-trim"],
                0.0015,
            )
        )
    parts.extend(
        (
            block(
                f"{name} bottom frame rail",
                (left + 0.016, y - 0.005, bottom + 0.008),
                (right - 0.016, y + 0.006, bottom + 0.035),
                mats[f"{name}-trim"],
                0.001,
            ),
            block(
                f"{name} horizontal batten",
                (left + 0.021, y - 0.007, 1.482),
                (right - 0.021, y + 0.001, 1.512),
                mats[f"{name}-trim"],
                0.001,
            ),
        )
    )
    for offset in (0.18, 0.72):
        x = left + offset * (right - left)
        parts.append(
            block(
                f"{name} overhead hanger",
                (x - 0.027, -0.011, top - 0.03),
                (x + 0.027, 0.011, 3.18),
                mats["iron"],
            )
        )
    if name == "ochre":
        parts.append(
            block(
                "Shared brass ochre identification badge",
                (-0.072, y - 0.013, 1.782),
                (0.072, y + 0.001, 1.836),
                mats["brass"],
                0.006,
            )
        )
    else:
        x = spec["socket_x"] / 1000
        sz = LAYOUT["socket_z"] / 1000
        sy = LAYOUT["socket_y_offset"] / 1000
        parts.append(
            block(
                f"{name} steel socket mounting plate",
                (x - 0.082, sy + 0.004, sz - 0.058),
                (x + 0.082, y + 0.001, sz + 0.058),
                mats["steel"],
                0.009,
            )
        )
        parts.append(
            cylinder(
                f"{name} round socket rim", (x, sy, sz), 0.047, 0.014, mats["rim"], True
            )
        )
        parts.append(
            cylinder(
                f"{name} socket cavity",
                (x, sy - 0.0076, sz),
                0.031,
                0.002,
                mats["black"],
                True,
            )
        )
        for dx in (-0.060, 0.060):
            parts.append(
                cylinder(
                    "Socket plate screw",
                    (x + dx, sy + 0.003, sz),
                    0.006,
                    0.004,
                    mats["iron"],
                    True,
                )
            )
    for obj in parts:
        obj["flat"] = name
        no_secondary_rays(obj)
    return parts


def strips(scene: Scene, mats: dict[str, Material]) -> dict[str, Obj]:
    tape = {}
    for key, spec in LAYOUT["strips"].items():
        x, y = (value / 1000 for value in spec["center"])
        tape[key] = block(
            f"Floor strip {key}",
            (x - 0.365, y - 0.016, DECK),
            (x + 0.365, y + 0.016, DECK + 0.004),
            mats["tape"],
            0.001,
        )
        no_secondary_rays(tape[key])
        block(
            f"Strip {key} stencil backing",
            (x - 0.082, y - 0.305, DECK),
            (x + 0.082, y - 0.161, DECK + 0.004),
            mats["label"],
            0.004,
        )
        text = bpy.data.curves.new(f"Strip label {key}", "FONT")
        text.body, text.align_x, text.align_y, text.size = (
            key,
            "CENTER",
            "CENTER",
            0.120,
        )
        obj = bpy.data.objects.new(f"Strip label {key}", text)
        scene.collection.objects.link(obj)
        obj.location = (x, y - 0.236, DECK + 0.006)
        text.materials.append(mats["inlay"])
    return tape


def project(scene: Scene, camera: Obj, point: Point) -> tuple[float, float]:
    u, v, _ = world_to_camera_view(scene, camera, Vector(point))
    return u * scene.render.resolution_x, (1 - v) * scene.render.resolution_y


def corners(objects: Iterable[Obj]) -> list[Point]:
    return [
        tuple(obj.matrix_world @ Vector(p)) for obj in objects for p in obj.bound_box
    ]


def ray_hit(scene: Scene, camera: Obj, px: float, py: float, focal: float) -> str:
    w, h = scene.render.resolution_x, scene.render.resolution_y
    local = Vector(((px - w / 2) / focal, (h / 2 - py) / focal, -1)).normalized()
    vector = camera.matrix_world.to_quaternion() @ local
    dep = bpy.context.evaluated_depsgraph_get()
    hit, _, _, _, obj, _ = scene.ray_cast(dep, camera.location, vector)
    return str(obj.get("flat", obj.name)) if hit else ""


def inspect_overlap(
    scene: Scene,
    cam: Obj,
    original: int,
    slots: tuple[int, ...],
    focal: float,
) -> Record:
    a, b = ("red", "ochre") if original == 1 else ("ochre", "blue")
    slots_by_name = dict(zip(FLATS, slots))
    near, far = sorted((a, b), key=slots_by_name.__getitem__)
    depth = {name: slots_by_name[name] * PITCH / 1000 - 0.020 for name in (a, b)}
    if original == 1 and near == "ochre":
        px, _ = project(scene, cam, (-0.380, depth[far], 1.040))
        _, py = project(scene, cam, (0, depth[near], 1.040))
        offsets = ((0, -22), (0, 22))
    else:
        boundary = LAYOUT["flats"][near]["span_x"][0 if near == "blue" else 1] / 1000
        px, _ = project(scene, cam, (boundary, depth[near], 1.494))
        _, py = project(scene, cam, (0, depth[far], 1.494))
        offsets = ((22, 0), (-22, 0)) if near == "blue" else ((-22, 0), (22, 0))
    samples = [(round(px + dx, 3), round(py + dy, 3)) for dx, dy in offsets]
    hits = [ray_hit(scene, cam, x, y, focal) for x, y in samples]
    if hits != [near, far]:
        raise ValueError(
            f"Expected the two faces at the termination, found {hits} near {samples}."
        )
    support = (
        "rear flat stile meets ochre lower rail"
        if original == 1 and near == "ochre"
        else "rear batten meets foreground stile"
    )
    return {
        "near": near,
        "far": far,
        "test_pixels": samples,
        "ray_hits": hits,
        "feature": support,
    }


def scenery_rack(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    scene = g.scene()
    g.configure_render(
        scene, preset.width, preset.height, preset.threads, preset.samples
    )
    scene.cycles.max_bounces = 2
    scene.cycles.use_denoising = request.stage != "prototype"
    scene.render.image_settings.color_mode = "RGB"
    scene.world.use_nodes = True
    bg = scene.world.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (0.72, 0.77, 0.81, 1)
    bg.inputs["Strength"].default_value = 0.77
    area((0, -4.0, 5.6), 7.0, 1750)
    area((5.9, -0.3, 5.1), 5.0, 900)

    colors = {
        "red": (0.44, 0.073, 0.051),
        "ochre": (0.59, 0.354, 0.091),
        "blue": (0.067, 0.234, 0.369),
        "red-trim": (0.225, 0.035, 0.026),
        "ochre-trim": (0.347, 0.193, 0.043),
        "blue-trim": (0.043, 0.130, 0.203),
        "oak": (0.37, 0.209, 0.082),
        "inlay": (0.68, 0.56, 0.34),
        "black": (0.022, 0.018, 0.017),
        "curtain": (0.040, 0.033, 0.030),
        "iron": (0.058, 0.059, 0.058),
        "steel": (0.39, 0.39, 0.35),
        "rim": (0.58, 0.55, 0.48),
        "brass": (0.53, 0.42, 0.22),
        "tape": (0.77, 0.65, 0.35),
        "label": (0.070, 0.061, 0.049),
        "canvas": (0.31, 0.27, 0.19),
        "cloth": (0.23, 0.20, 0.14),
    } | {
        f"deck-{i}": (tone, tone * 0.91, tone * 0.81)
        for i, tone in enumerate((0.16, 0.17, 0.18, 0.20))
    }
    mats = {
        key: paint(
            key,
            value,
            request.stage != "prototype" and key not in {"inlay", "tape", "label"},
            (9, 9, 105)
            if key == "oak"
            else (40, 7, 15)
            if key.startswith("deck")
            else (40, 12, 28),
        )
        for key, value in colors.items()
    }

    toe, rails = floor(scene, mats, request.stage != "prototype")
    for slot in LAYOUT["available_tracks"]:
        y = slot * PITCH / 1000
        block(
            "Suspension carrier track",
            (-4.15, y - 0.026, 3.15),
            (3.22, y + 0.026, 3.21),
            mats["iron"],
        )
    props = surroundings(mats, request.extra_clutter)
    panels = {name: flat(name, mats) for name in FLATS}
    panel_y = {obj.name: obj.location.y for pieces in panels.values() for obj in pieces}
    tape = strips(scene, mats)
    cast = tuple(obj for parts in panels.values() for obj in parts) + tuple(
        tape.values()
    )

    def prepare(capture: Capture) -> Scene:
        state, _, slots = capture_state(capture.variant, capture.view.id)
        width, height = camera_geometry(capture.view.id)[3]
        scene.render.resolution_x, scene.render.resolution_y = width, height
        for name, slot in zip(FLATS, slots, strict=True):
            for obj in panels[name]:
                obj.location.y = panel_y[obj.name] + slot * PITCH / 1000
        for key, vector in directions(capture.variant, state).items():
            tape[key].rotation_euler.z = atan2(vector[1], vector[0])
        return scene

    def inspect(scene: Scene, cam: Obj, capture: Capture) -> Record:
        state, original, slots = capture_state(capture.variant, capture.view.id)
        width, height = camera_geometry(capture.view.id)[3]
        focal = cam.data.lens * max(width, height) / 36

        def screen(point: Point) -> tuple[float, float]:
            return project(scene, cam, point)

        result = {
            "state": state,
            "original_view": original,
            "slots": list(slots),
            "image_size": [width, height],
        }
        for name, slot in zip(FLATS, slots, strict=True):
            slab = panels[name][0]
            expected = slot * PITCH / 1000
            if abs(slab.matrix_world.translation.y - expected) > 0.00001:
                raise ValueError("An evaluated slab is off its selected track.")
        socket_centers = {
            name: [
                int(round(1000 * coordinate))
                for coordinate in next(
                    obj for obj in panels[name] if obj.name.endswith("socket rim")
                ).matrix_world.translation
            ]
            for name in ("red", "blue")
        }
        expected_centers = {
            name: [
                LAYOUT["flats"][name]["socket_x"],
                slot * PITCH + LAYOUT["socket_y_offset"],
                LAYOUT["socket_z"],
            ]
            for name, slot in zip(FLATS, slots, strict=True)
            if name != "ochre"
        }
        if socket_centers != expected_centers:
            raise ValueError(
                f"Evaluated socket centers differ from the authored anchors: {socket_centers}."
            )
        result["socket_centers_mm"] = socket_centers
        if original in (1, 2):
            far_name = "blue" if original == 1 else "red"
            edge_x = [screen(p)[0] for p in corners(panels[far_name])]
            hidden = min(edge_x) - width if original == 1 else -max(edge_x)
            board_row = max(screen(p)[1] for p in corners([toe]) if p[2] > TOE - 0.006)
            track_gap = min(screen(p)[1] - board_row for p in corners(rails))
            hanger_gap = -max(
                screen(p)[1]
                for panel in panels.values()
                for obj in panel
                if "hanger" in obj.name
                for p in corners([obj])
            )
            if hidden <= 17 or track_gap <= 5 or hanger_gap <= 60:
                raise ValueError(
                    f"Occupied rail exposure in {capture}: {hidden}, {track_gap}."
                )
            result |= inspect_overlap(scene, cam, original, slots, focal)
            result |= {
                "omitted_flat_margin_px": hidden,
                "track_margin_px": track_gap,
                "hanger_margin_px": hanger_gap,
            }
        else:
            hidden = -max(
                screen(p)[0] for pieces in panels.values() for p in corners(pieces)
            )
            if hidden <= 15:
                raise ValueError("The overhead frame exposes a flat.")
            result |= {"all_flat_margin_px": hidden}
        return result

    def finish(output: Path, captures: list[RenderedCapture]) -> Record:
        return {
            "authored_layout": layout,
            "stage": request.stage,
            "background_props": [obj.name for obj in props],
            "direct_geometry_without_secondary_rays": all(
                not obj.visible_shadow
                and not obj.visible_diffuse
                and not obj.visible_glossy
                and not obj.visible_transmission
                and not obj.visible_volume_scatter
                for obj in cast
            ),
            "answers": {
                variant: {state: answer(variant, state) for state in states}
                for variant, states in STATES.items()
            },
            "captures_inspected": [
                {
                    "variant": item.capture.variant,
                    "view": item.capture.view.id,
                    "sha256": item.sha256,
                    "findings": item.findings,
                }
                for item in captures
            ],
        }

    return CaptureSession(prepare, inspect, finish_pool=finish)
