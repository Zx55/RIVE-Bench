"""Build and ray-check the physical cabinet for the shared capture loop."""

from itertools import product
from math import pi
from pathlib import Path

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

from spatial_benchmark.blender import geometry as g
from spatial_benchmark.blender.objects import area, cube, cylinder
from spatial_benchmark.dataset.authoring.spec import (
    Capture,
    CaptureSession,
    Record,
    RenderedCapture,
    RenderRequest,
)
from spatial_benchmark.dataset.case import RenderPreset
from spatial_benchmark.dataset.cases.case_021_library_sorter.layout import (
    CAPTURES,
    MOUTH_Y,
    MOUTHS,
    SIZE,
    TAB_HALF,
    TAB_Y,
    TAB_Z,
    TAG,
    Item,
    RGB,
    Vec3,
    World,
    drop_box,
    geometry,
    intersects,
    metres,
    parts,
    state,
    verdict,
)

Scene, Obj, Mat = bpy.types.Scene, bpy.types.Object, bpy.types.Material


def linear(value: int) -> float:
    f = value / 255.0
    return ((f + 0.055) / 1.055) ** 2.4 if f > 0.04045 else f / 12.92


def finish(color: RGB, roughness: float = 0.83) -> Mat:
    material = bpy.data.materials.new(f"Coated surface {color}")
    material.diffuse_color = (*(linear(v) for v in color), 1.0)
    material.use_nodes = True
    shader = material.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = material.diffuse_color
    shader.inputs["Roughness"].default_value = roughness
    shader.inputs["Specular IOR Level"].default_value = 0.12
    return material


def vector_center(part: Item) -> Vec3:
    return tuple((a + b) / 2 for a, b in zip(part.lo, part.hi, strict=True))


def make_part(part: Item, paint: Mat, dressed: bool) -> Obj:
    dims = tuple(b - a for a, b in zip(part.lo, part.hi, strict=True))
    chamfer = min(0.005, min(dims) / 12000) if dressed and min(dims) > 3 else 0
    return cube(part.name, metres(vector_center(part)), metres(dims), paint, chamfer)


def label(
    name: str, body: str, xyz: Vec3, material: Mat, size: float, *, rear: bool = False
) -> Obj:
    data = bpy.data.curves.new(name, type="FONT")
    data.body = body
    data.size = size
    data.align_x = "CENTER"
    data.extrude = 0.00015
    obj = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(obj)
    obj.location = xyz
    obj.rotation_euler = (pi / 2, 0.0, pi if rear else 0.0)
    data.materials.append(material)
    return obj


def surroundings(dressed: bool, extra: bool) -> list[Obj]:
    wall = finish((167, 173, 161))
    metal = finish((98, 114, 117))
    trolley = finish((76, 109, 121))
    paper = finish((230, 222, 200))
    wood = finish((143, 104, 69))
    print_ink = finish((58, 66, 60))
    objects = [
        cube(
            "Rear processing room partition",
            (0.0, 5.72, 1.47),
            (12.0, 0.12, 2.94),
            wall,
            0.004,
        ),
        cube(
            "Left processing room partition",
            (-5.15, 1.85, 1.47),
            (0.12, 7.7, 2.94),
            wall,
            0.004,
        ),
        cube(
            "Right processing room partition",
            (5.15, 1.85, 1.47),
            (0.12, 7.7, 2.94),
            wall,
            0.004,
        ),
    ]
    if dressed:
        for x in (-1.93, -1.27, 1.28, 1.93):
            for z in (1.13, 1.89):
                bolt = cylinder(
                    "Small black access-panel fixing",
                    (x, -0.088, z),
                    0.012,
                    0.012,
                    print_ink,
                )
                bolt.rotation_euler.x = pi / 2
                objects.append(bolt)
        for x in (-1.45, 1.45):
            objects.append(
                cube(
                    "Rear cabinet louver border",
                    (x, 1.939, 1.56),
                    (0.61, 0.019, 0.29),
                    metal,
                    0.013,
                )
            )
            for z in (1.49, 1.56, 1.63):
                objects.append(
                    cube(
                        "Rear vent louver",
                        (x, 1.951, z),
                        (0.54, 0.021, 0.017),
                        print_ink,
                        0.003,
                    )
                )
        objects.append(
            cube(
                "Mounting panel for service plaque",
                (0.0, 1.938, 1.53),
                (0.77, 0.016, 0.14),
                paper,
                0.008,
            )
        )
        objects.append(
            label(
                "Rear plaque",
                "LIBRARY RETURNS",
                (0.0, 1.949, 1.516),
                print_ink,
                0.038,
                rear=True,
            )
        )
        objects.append(
            label(
                "Front service marking",
                "SERVICE ACCESS",
                (0.0, -0.145, 1.948),
                paper,
                0.044,
            )
        )
    if extra:
        covers = [
            finish(color)
            for color in ((124, 69, 70), (74, 109, 118), (167, 124, 66), (113, 123, 87))
        ]
        for side in (-1, 1):
            x, y = side * 3.10, 2.27 if side > 0 else 2.52
            for z in (0.17, 0.66):
                objects.append(
                    cube(
                        "Library cart shelf",
                        (x, y, z),
                        (0.60, 0.80, 0.035),
                        trolley,
                        0.011,
                    )
                )
            for dx, dy in product((-0.26, 0.26), (-0.34, 0.34)):
                objects.append(
                    cube(
                        "Library cart steel upright",
                        (x + dx, y + dy, 0.48),
                        (0.035, 0.035, 0.80),
                        metal,
                        0.005,
                    )
                )
                wheel = cylinder(
                    "Library cart caster",
                    (x + dx, y + dy, 0.064),
                    0.060,
                    0.033,
                    print_ink,
                )
                wheel.rotation_euler.y = pi / 2
                objects.append(wheel)
            for idx in range(6):
                bx = x - 0.21 + idx * 0.083
                height = (0.21, 0.24, 0.19)[idx % 3]
                objects.append(
                    cube(
                        "Returned book binding",
                        (bx, y + 0.11, 0.68 + height / 2),
                        (0.069, 0.232, height),
                        covers[idx % 4],
                        0.006,
                    )
                )
                objects.append(
                    cube(
                        "Returned book page block",
                        (bx, y + 0.112, 0.68 + height / 2),
                        (0.059, 0.236, height - 0.016),
                        paper,
                        0.003,
                    )
                )
            objects.append(
                cube(
                    "Stacked returns crate",
                    (x, y, 0.26),
                    (0.38, 0.52, 0.15),
                    wood,
                    0.012,
                )
            )
        for idx in range(3):
            objects.append(
                cube(
                    "Stack of return slips clear of cabinet stops",
                    (2.09, 0.50, 2.020 + idx * 0.011),
                    (0.22, 0.31, 0.010),
                    paper,
                    0.001,
                )
            )
    return objects


def lighting(scene: Scene) -> None:
    scene.world.use_nodes = True
    node = scene.world.node_tree.nodes.get("Background")
    node.inputs["Color"].default_value = (0.74, 0.79, 0.82, 1)
    node.inputs["Strength"].default_value = 0.22
    for coords, size, power, aim in (
        ((-2.5, -2.0, 2.86), 2.3, 270, (0.0, 0.0, 1.2)),
        ((2.5, -1.95, 2.91), 2.3, 285, (0.0, 0.0, 1.2)),
        ((0.0, 3.5, 2.9), 3.0, 310, (0.0, 1.3, 0.74)),
        ((0.0, 0.85, 3.02), 3.0, 230, (0.0, 1.0, 1.95)),
        ((-0.99, 0.42, 1.76), 0.23, 19, (-1.65, 1.56, 1.43)),
        ((0.99, 0.42, 1.76), 0.23, 19, (1.65, 1.56, 1.43)),
    ):
        light = area(coords, size, power)
        light.rotation_euler = (
            (Vector(aim) - light.location).to_track_quat("-Z", "Y").to_euler()
        )
    shelf_light = area((0.0, 2.16, 0.64), 3.3, 15)
    shelf_light.data.shape = "RECTANGLE"
    shelf_light.data.size_y = 0.06
    direction = Vector((0.0, 1.14, 0.42)) - shelf_light.location
    shelf_light.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()


def pixel(scene: Scene, cam: Obj, point: Vec3) -> list[float]:
    u, v, _ = world_to_camera_view(scene, cam, Vector(metres(point)))
    return [round(u * SIZE[0], 3), round((1 - v) * SIZE[1], 3)]


def ray_object(scene: Scene, cam: Obj, point: Vec3, offset: float = 0.002) -> str:
    vector = Vector(metres(point)) - cam.location
    depsgraph = bpy.context.evaluated_depsgraph_get()
    hit, _, _, _, obj, _ = scene.ray_cast(
        depsgraph, cam.location, vector.normalized(), distance=vector.length + offset
    )
    return obj.name if hit else "none"


def world_bounds(obj: Obj) -> tuple[Vec3, Vec3]:
    values = tuple(obj.matrix_world @ Vector(p) * 1000 for p in obj.bound_box)
    return tuple(
        tuple(round(edge(p[axis] for p in values), 4) for axis in range(3))
        for edge in (min, max)
    )


def marker_projections(scene: Scene, cam: Obj, current: World, role: int) -> Record:
    if role == 1:
        chart = [
            (-2465, 875, 2027),
            (2465, 875, 2027),
            (2465, 1200, 2027),
            (-2465, 1200, 2027),
        ]
        centers = [(x, 1035, 2052) for x in current.stops]
        return {
            "chart": [pixel(scene, cam, p) for p in chart],
            "cap_centers": [pixel(scene, cam, p) for p in centers],
        }
    if role == 4:
        y0, y1 = MOUTH_Y
        chart = [(-2465, y0, 482), (2465, y0, 482), (2465, y1, 482), (-2465, y1, 482)]
        mouths = {
            label: [
                pixel(scene, cam, p)
                for p in ((lo, y0, 482), (hi, y0, 482), (hi, y1, 482), (lo, y1, 482))
            ]
            for (lo, hi), label in zip(MOUTHS, current.trays, strict=True)
        }
        markers = [(-2465, 1954, 706), (2465, 1954, 706), (2465, 1954, 648)]
        return {
            "chart": [pixel(scene, cam, p) for p in chart],
            "mouths": mouths,
            "end_bands": [pixel(scene, cam, p) for p in markers],
        }
    x, count = (-1900, 1) if role == 2 else (1900, 3)
    notches = [(x + (k - (count - 1) / 2) * 66, 1555, 1421) for k in range(count)]
    return {
        "notches": [pixel(scene, cam, p) for p in notches],
        "notch_hits": [ray_object(scene, cam, p) for p in notches],
        "recess_center": pixel(scene, cam, (x, 1562, 1535)),
    }


def sorter_scene(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    if layout != geometry():
        raise ValueError("The sorter layout differs from the governed world.")
    scene = g.scene()
    g.configure_render(
        scene, preset.width, preset.height, preset.threads, preset.samples
    )
    scene.render.image_settings.color_mode = "RGB"
    scene.cycles.max_bounces = 3
    scene.cycles.glossy_bounces = 1
    scene.cycles.caustics_reflective = False
    scene.cycles.caustics_refractive = False
    dressed = request.stage != "prototype"
    props = surroundings(dressed, request.extra_clutter)
    lighting(scene)

    initial = parts(state("base", "base"))
    colors = {
        part.color
        for variant in ("base", "twin")
        for key in layout["states"][variant]
        for part in parts(state(variant, key))
    }
    paints = {color: finish(color) for color in sorted(colors)}
    objects = [make_part(part, paints[part.color], dressed) for part in initial]

    def prepare(capture: Capture) -> Scene:
        key, role = CAPTURES[capture.view.id]
        current = state(capture.variant, key)
        solids = parts(current)
        for item, obj in zip(solids, objects, strict=True):
            obj.location = metres(vector_center(item))
            obj.data.materials[0] = paints[item.color]
        view = capture.view
        cam = scene.objects.get(view.name)
        if cam is None:
            cam = g.perspective(view.eye, view.look_at, view.lens_mm)
            cam.name = view.name
            cam.data.sensor_width = 36
            if role == 1:
                cam.rotation_euler = (0.0, 0.0, 0.0)
        return scene

    def inspect(scene: Scene, cam: Obj, capture: Capture) -> Record:
        key, role = CAPTURES[capture.view.id]
        current = state(capture.variant, key)
        expected = role in (2, 3) and current.tab == (-1900 if role == 2 else 1900)
        points = list(
            product(
                (current.tab - TAB_HALF + 4, current.tab, current.tab + TAB_HALF - 4),
                (TAB_Y[0], (TAB_Y[0] + TAB_Y[1]) / 2, TAB_Y[1]),
                (TAB_Z[0] + 4, 1540, TAB_Z[1] - 4),
            )
        )
        hits = [ray_object(scene, cam, p) for p in points]
        visible = sum(hit == TAG for hit in hits)
        if visible != (len(points) if expected else 0):
            raise ValueError(
                f"View {role} in {key} leaks or misses the fixed tab: {hits}."
            )
        marks = marker_projections(scene, cam, current, role)
        rim_views = 0
        if role == 4:
            chart_points = list(product((-2465, 2465), MOUTH_Y, (482,)))
            rim_points = [
                (x, y, 482) for end in MOUTHS for x, y in product(end, MOUTH_Y)
            ]
            for point in (*chart_points, *rim_points):
                earlier = ray_object(scene, cam, point, offset=-0.016)
                if earlier != "none":
                    raise ValueError(
                        f"The tray frame hides a source rim at {point} behind {earlier}."
                    )
                rim_views += 1
        if (
            role in (2, 3)
            and not expected
            and any(not hit.startswith("witness notch") for hit in marks["notch_hits"])
        ):
            raise ValueError(
                f"The corresponding empty witness is not readable: {marks}."
            )
        blockers = []
        for obj in [*objects, *props]:
            if (
                obj.type == "MESH"
                and obj.name != "tray floor"
                and not obj.name.startswith("tray floor.")
            ):
                if intersects(drop_box(current), world_bounds(obj)):
                    blockers.append(obj.name)
        if blockers:
            raise ValueError(f"The vertical swept token intersects {blockers}.")
        source_box = [pixel(scene, cam, p) for p in points]
        return {
            "state": key,
            "role": role,
            "selected_mm": current.tab,
            "visible_tab_rays": visible,
            "sampled_tab_rays": len(points),
            "unobstructed_drop_box_mm": drop_box(current),
            "expected_positive": expected,
            "clear_rim_rays": rim_views,
            "marks": marks,
            "tab_bounds_px": [
                [min(p[i] for p in source_box), max(p[i] for p in source_box)]
                for i in (0, 1)
            ],
            "native_size": SIZE,
            "surface_hits": sorted(set(hits)),
        }

    def world(_root: Path, captures: list[RenderedCapture]) -> Record:
        rows = [
            {
                "variant": c.capture.variant,
                "view": c.capture.view.id,
                "path": c.capture.relative_path.as_posix(),
                "data": c.findings,
                "camera": c.camera,
                "sha256": c.sha256,
            }
            for c in captures
        ]
        return {
            "authored_layout": layout,
            "stage": request.stage,
            "extra_clutter": request.extra_clutter,
            "answers": {
                variant: {key: verdict(state(variant, key)) for key in keys}
                for variant, keys in layout["states"].items()
            },
            "captures_inspected": rows,
        }

    return CaptureSession(prepare, inspect_capture=inspect, finish_pool=world)
