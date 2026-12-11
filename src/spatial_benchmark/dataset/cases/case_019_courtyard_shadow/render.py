"""Render the courtyard and check its physical shadow and camera witnesses."""

from math import cos, pi, sin
from pathlib import Path
from random import Random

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
from spatial_benchmark.dataset.case import Point, RenderPreset
from spatial_benchmark.dataset.cases.case_019_courtyard_shadow.layout import (
    RIG_X,
    answer,
    landing,
)

Material = bpy.types.Material
Object = bpy.types.Object
Scene = bpy.types.Scene

COLORS = {
    "terracotta": (0.34, 0.151, 0.093),
    "slate": (0.153, 0.225, 0.241),
    "bronze": (0.43, 0.259, 0.093),
    "grout": (0.022, 0.024, 0.023),
    "shop_floor": (0.143, 0.141, 0.124),
    "screen": (0.083, 0.154, 0.143),
    "kick": (0.039, 0.062, 0.062),
    "wire": (0.072, 0.084, 0.084),
    "ring": (0.64, 0.106, 0.038),
    "amber": (0.8, 0.43, 0.062),
    "paper": (0.74, 0.73, 0.60),
    "ink": (0.019, 0.026, 0.023),
    "steel": (0.50, 0.57, 0.58),
    "anchor": (0.273, 0.32, 0.314),
    "trench": (0.068, 0.075, 0.075),
    "wall": (0.46, 0.45, 0.397),
    "rubber": (0.047, 0.057, 0.055),
    "wood": (0.346, 0.212, 0.116),
    "blue": (0.092, 0.177, 0.25),
    "white": (0.76, 0.784, 0.745),
    "leaf": (0.22, 0.111, 0.034),
}


def material(name: str, color: Point, detail: bool) -> Material:
    result = g.material(name, color, shader="diffuse")
    if not detail or not name.startswith("Paver"):
        return result

    # Pigment variation retains the stone texture under physically diffuse sun.
    # A normal map or glossy lobe would reveal a lighting cue independently of
    # the marked calibration post when the bearing changes in the omit-1 world.
    tree = result.node_tree
    surface = next(node for node in tree.nodes if node.type == "BSDF_DIFFUSE")
    uv = tree.nodes.new("ShaderNodeTexCoord")
    noise = tree.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 28
    noise.inputs["Detail"].default_value = 3.2
    tree.links.new(uv.outputs["UV"], noise.inputs["Vector"])
    tint = tree.nodes.new("ShaderNodeValToRGB")
    tint.color_ramp.elements[0].color = (*(0.82 * c for c in color), 1)
    tint.color_ramp.elements[1].color = (*(1.12 * c for c in color), 1)
    tree.links.new(noise.outputs["Fac"], tint.inputs["Fac"])
    tree.links.new(tint.outputs["Color"], surface.inputs["Color"])
    return result


def mesh(
    name: str, vertices: list[Point], faces: list[tuple[int, ...]], scene: Scene
) -> Object:
    data = bpy.data.meshes.new(name)
    data.from_pydata(vertices, [], faces)
    data.update()
    obj = bpy.data.objects.new(name, data)
    scene.collection.objects.link(obj)
    return obj


def pavers(
    scene: Scene,
    layout: Record,
    state: Record,
    palette: dict[str, Material],
    detail: bool,
) -> None:
    low, high = [
        (state["drain_y"] + side * layout["drain_half"]) / 1000 for side in (-1, 1)
    ]
    # The receiver remains at z=0. Mortar and the drain invert are below it.
    for start, end in [(-20, low), (high, 23)]:
        cube(
            "Paving mortar bed",
            (0, (start + end) / 2, -0.052),
            (28, end - start, 0.087),
            palette["grout"],
            0,
        )
    cube(
        "Recessed drain invert",
        (0, (low + high) / 2, -0.138),
        (28, high - low, 0.058),
        palette["trench"],
        0,
    )

    colors = [
        (0.313 + i * 0.016, 0.296 + i * 0.015, 0.258 + i * 0.013) for i in range(5)
    ]
    mats = [material(f"Paver {i}", color, detail) for i, color in enumerate(colors)]
    mats.extend(palette[name] for name in ("terracotta", "slate", "bronze"))
    x_breaks = sorted(
        {*(i / 2 for i in range(-28, 29)), -0.095, 0.095, 1.905, 2.095} - {0, 2}
    )
    band = state["band_y"] / 1000
    stripe_bounds = (band - 0.081, band - 0.029, band + 0.029, band + 0.081)
    y_breaks = sorted({*(i / 2 for i in range(-40, 47)), low, high, *stripe_bounds})
    vertices, faces, indices = [], [], []
    for i, (x0, x1) in enumerate(zip(x_breaks[:-1], x_breaks[1:], strict=True)):
        for y0, y1 in zip(y_breaks[:-1], y_breaks[1:], strict=True):
            if low <= (y0 + y1) / 2 <= high:
                continue
            reserve = 0.004
            xa, xb = x0 + reserve, x1 - reserve
            ya = y0 if y0 == high else y0 + reserve
            yb = y1 if y1 == low else y1 - reserve
            if ya >= yb:
                continue
            k = len(vertices)
            vertices.extend([(xa, ya, 0), (xb, ya, 0), (xb, yb, 0), (xa, yb, 0)])
            faces.append((k, k + 1, k + 2, k + 3))
            is_brass = (y0, y1) in (stripe_bounds[:2], stripe_bounds[2:])
            indices.append(
                7
                if is_brass
                else 5
                if x0 == -0.095
                else 6
                if x0 == 1.905
                else i * 3 % 5
            )
    slabs = mesh("Flush half-metre court paving", vertices, faces, scene)
    for mat in mats:
        slabs.data.materials.append(mat)
    uv = slabs.data.uv_layers.new(name="Per-paver UV")
    for poly, index in zip(slabs.data.polygons, indices, strict=True):
        poly.material_index = index
        for loop, coordinate in zip(
            poly.loop_indices, ((0, 0), (1, 0), (1, 1), (0, 1)), strict=True
        ):
            uv.data[loop].uv = coordinate


def annulus(
    scene: Scene,
    name: str,
    center: Point,
    radii: tuple[float, float],
    thickness: float,
    coating: Material,
) -> Object:
    steps = 96
    vertices = [
        (
            radius * cos(i * 2 * pi / steps),
            radius * sin(i * 2 * pi / steps),
            side * thickness / 2,
        )
        for side in (-1, 1)
        for radius in radii
        for i in range(steps)
    ]
    faces = []
    for a in range(steps):
        b = (a + 1) % steps
        c = steps
        faces.extend(
            [
                (a, a + c, b + c, b),
                (2 * c + a, 2 * c + b, 3 * c + b, 3 * c + a),
                (a, b, 2 * c + b, 2 * c + a),
                (c + a, 3 * c + a, 3 * c + b, c + b),
            ]
        )
    obj = mesh(name, vertices, faces, scene)
    obj.location = center
    obj.data.materials.append(coating)
    return obj


def text(
    scene: Scene,
    label: str,
    where: Point,
    size: float,
    ink: Material,
    rotation: Point = (0, 0, 0),
) -> None:
    curve = bpy.data.curves.new(f"Sign {label}", "FONT")
    curve.body, curve.align_x, curve.align_y = label, "CENTER", "CENTER"
    curve.size = size
    obj = bpy.data.objects.new(f"Text {label}", curve)
    scene.collection.objects.link(obj)
    obj.location = where
    obj.rotation_euler = rotation
    obj.data.materials.append(ink)


def rig(
    scene: Scene, state: Record, palette: dict[str, Material], dressed: bool
) -> Object:
    x = RIG_X
    cube(
        "Service room floor",
        (x, -3.0, -0.072),
        (13, 10, 0.144),
        palette["shop_floor"],
        0,
    )
    cube(
        "Concrete tool bay rear wall",
        (x, 0.51, 2.07),
        (13, 0.20, 4.14),
        palette["wall"],
    )
    cube("Tool bay canopy", (x, -3.0, 4.1), (13, 10, 0.2), palette["wall"])
    for side in (-1, 1):
        cube(
            "Tool bay side wall",
            (x + side * 6.45, -3, 2.0),
            (0.16, 10, 4),
            palette["wall"],
        )
    cube(
        "Height check backing",
        (x + 0.30, 0.324, 1.81),
        (3.10, 0.07, 3.55),
        palette["paper"],
    )
    cube(
        "Floor-indexed height scale",
        (x - 0.60, -0.132, 1.68),
        (0.55, 0.016, 3.36),
        palette["paper"],
    )
    for dm in range(34):
        z = dm / 10
        if dm == 0:
            z = 0.012
        longer = dm % 5 == 0
        width = 0.19 if longer else 0.08
        cube(
            "Height graduation",
            (x - 0.49, -0.143, z),
            (width, 0.003, 0.009),
            palette["ink"],
            0,
        )
        if longer:
            text(
                scene,
                f"{dm / 10:.1f}",
                (x - 0.76, -0.144, max(z, 0.057)),
                0.124,
                palette["ink"],
                (pi / 2, 0, 0),
            )
    text(
        scene, "METRES", (x - 0.65, -0.142, 3.27), 0.076, palette["ink"], (pi / 2, 0, 0)
    )
    text(
        scene,
        "RING HEIGHT CHECK",
        (x + 0.68, 0.287, 3.14),
        0.125,
        palette["ink"],
        (pi / 2, 0, 0),
    )
    h = state["ring"][2] / 1000
    for offset in (-0.025, 1.27):
        cube(
            "Inspection rig upright",
            (x + offset, -0.11, 1.72),
            (0.075, 0.11, 3.44),
            palette["kick"],
        )
        cube(
            "Bolted shoe",
            (x + offset, -0.13, 0.025),
            (0.18, 0.20, 0.048),
            palette["steel"],
        )
    for start, end in [(-0.025, 0.49), (0.95, 1.27)]:
        cube(
            "Spare ring suspension",
            (x + (start + end) / 2, -0.14, h),
            (end - start, 0.016, 0.009),
            palette["wire"],
            0,
        )
    result = annulus(
        scene,
        "Spare checking ring",
        (x + 0.72, -0.14, h),
        (0.23, 0.13),
        0.006,
        palette["ring"],
    )
    area((x - 1.1, -2.5, 3.88), 3.0, 430)
    fill = area((x + 1.92, -4.2, 2.6), 3.2, 115)
    fill.rotation_euler = (
        Vector((-0.42, 0.70, -0.24)).to_track_quat("-Z", "Y").to_euler()
    )
    if dressed:
        cube(
            "Low tool bench",
            (x + 2.9, 0.04, 0.84),
            (1.22, 0.70, 0.052),
            palette["wood"],
        )
        for dx in (-0.50, 0.50):
            cube(
                "Bench leg",
                (x + 2.9 + dx, 0.03, 0.40),
                (0.065, 0.42, 0.8),
                palette["kick"],
            )
        cube(
            "Closed blue parts crate",
            (x + 2.73, 0.026, 0.99),
            (0.48, 0.38, 0.25),
            palette["blue"],
            0.025,
        )
        for i in range(3):
            cube(
                "Stacked loose paver in tool bay",
                (x - 2.23, -0.04, 0.07 + 0.07 * i),
                (0.56, 0.54, 0.067),
                palette["wall"],
                0.010,
            )
        cube(
            "Laminated tool-bay notice",
            (x - 1.86, 0.38, 2.35),
            (0.78, 0.011, 0.41),
            palette["paper"],
        )
        text(
            scene,
            "SERVICE BAY",
            (x - 1.86, 0.372, 2.40),
            0.083,
            palette["kick"],
            (pi / 2, 0, 0),
        )
        text(
            scene,
            "RETURN TOOLS HERE",
            (x - 1.86, 0.372, 2.30),
            0.053,
            palette["kick"],
            (pi / 2, 0, 0),
        )
    return result


def work_court(
    scene: Scene,
    layout: Record,
    state: Record,
    palette: dict[str, Material],
    detail: bool,
) -> Record:
    pavers(scene, layout, state, palette, detail)
    screening = cube(
        "Continuous privacy screen", (0, 0, 0.8), (23, 0.12, 1.6), palette["screen"], 0
    )
    for side in (-1, 1):
        cube(
            "Screen kick plate",
            (0, side * 0.0601, 0.042),
            (23, 0.001, 0.084),
            palette["kick"],
            0,
        )
        for i in range(-22, 23):
            cube(
                "Flush screen panel seam",
                (i / 2, side * 0.0601, 0.84),
                (0.008, 0.0004, 1.51),
                palette["kick"],
                0,
            )
    px, py = (n / 1000 for n in layout["post_base"])
    height = layout["post_height"] / 1000
    reference = cube(
        "One metre reference stake",
        (px, py, height / 2),
        (0.086, 0.041, height),
        palette["amber"],
        0,
    )
    cube("Stake footing", (px, py, 0.016), (0.19, 0.16, 0.032), palette["anchor"])
    cube(
        "Reference top cap",
        (px, py, height - 0.014),
        (0.091, 0.045, 0.028),
        palette["kick"],
        0,
    )
    cube(
        "Metre height tab",
        (px + 0.130, py - 0.020, 0.866),
        (0.314, 0.012, 0.138),
        palette["paper"],
        0.004,
    )
    text(
        scene,
        "1 m",
        (px + 0.147, py - 0.027, 0.866),
        0.108,
        palette["ink"],
        (pi / 2, 0, 0),
    )
    tx, ty, h = (n / 1000 for n in state["ring"])
    thick = layout["ring_thickness"] / 1000
    radii = tuple(n / 1000 for n in layout["ring_radii"])
    target = annulus(
        scene, "Installed suspended ring", (tx, ty, h), radii, thick, palette["ring"]
    )
    supports = (-13.45, 13.45)
    for start, end in [(supports[0], tx - radii[0]), (tx + radii[0], supports[1])]:
        cube(
            "Taut overhead wire",
            ((start + end) / 2, ty, h),
            (end - start, 0.023, 0.011),
            palette["wire"],
            0,
        )
    for x in supports:
        cube(
            "Remote suspension post", (x, ty, h / 2), (0.13, 0.12, h), palette["screen"]
        )

    y, half = state["drain_y"] / 1000, layout["drain_half"] / 1000
    for side in (-1, 1):
        cube(
            "Recessed steel drain rim",
            (0, y + side * (half - 0.008), -0.011),
            (28, 0.015, 0.021),
            palette["anchor"],
            0.002,
        )
    plates = []
    for i, (left, right) in enumerate(state["plates"], 1):
        x0, x1 = left / 1000, right / 1000
        plates.append(
            cube(
                f"Full-width drain cover {i}",
                ((x0 + x1) / 2, y, -0.009),
                (x1 - x0, half * 2, 0.018),
                palette["steel"],
                0,
            )
        )
        for x in (x0 + 0.06, x1 - 0.06):
            for dy in (-0.068, 0.068):
                cylinder(
                    "Countersunk drain fixing",
                    (x, y + dy, 0.0004),
                    0.011,
                    0.0008,
                    palette["anchor"],
                )
    anchors = []
    ay = state["anchor_y"] / 1000
    for i, ax in enumerate(layout["anchor_x"], 1):
        x = ax / 1000
        anchors.append(
            annulus(
                scene,
                f"Flush ground anchor {i}",
                (x, ay, 0.0008),
                (0.116, 0.056),
                0.0016,
                palette["anchor"],
            )
        )
        cylinder(
            "Recessed socket black well", (x, ay, 0.0003), 0.056, 0.0006, palette["ink"]
        )
        text(scene, str(i), (x, ay + 0.39, 0.002), 0.43, palette["ink"], (0, 0, pi))
    return {
        "target": target,
        "screen": screening,
        "post": reference,
        "plates": plates,
        "anchors": anchors,
    }


def leaf_litter(scene: Scene, state: Record, material: Material) -> None:
    shift = state["query_shift"] / 1000
    sites = [
        (-1.27, -13.9),
        (3.72, -13.1),
        (-0.27, -4.82),
        (4.12, -5.4),
        (-7.72, 0.9),
        (-7.41, 2.08),
        (3.57, 8.20 + shift),
        (-3.8, 8.11 + shift),
    ]
    random = Random(75)
    vertices, faces = [], []
    for x, y in sites:
        for _ in range(5):
            x0 = x + random.uniform(-0.19, 0.19)
            y0 = y + random.uniform(-0.15, 0.15)
            angle = random.uniform(0, 2 * pi)
            length = random.uniform(0.028, 0.059)
            width = length * random.uniform(0.21, 0.38)
            u = Vector((cos(angle), sin(angle), 0))
            v = Vector((-sin(angle), cos(angle), 0))
            center = Vector((x0, y0, 0.001))
            k = len(vertices)
            vertices.extend(
                tuple(p)
                for p in (
                    center - u * length / 2,
                    center - v * width,
                    center + u * length / 2,
                    center + v * width,
                    center + Vector((0, 0, 0.005)),
                )
            )
            faces.extend((k + i, k + (i + 1) % 4, k + 4) for i in range(4))
    litter = mesh(
        "Small autumn leaves beside the working patches", vertices, faces, scene
    )
    litter.data.materials.append(material)


def sunlight(scene: Scene, state: Record) -> Object:
    scene.world.use_nodes = True
    background = scene.world.node_tree.nodes.get("Background")
    background.inputs["Color"].default_value = (0.71, 0.81, 1.0, 1)
    background.inputs["Strength"].default_value = 0.29
    light = bpy.data.lights.new("Courtyard sunlight", "SUN")
    direction = Vector((state["d"][0] / 1000, state["d"][1] / 1000, -1))
    # With normalized direction in the light object, this yields the same
    # direct irradiance on horizontal diffuse paving at each alternate bearing.
    light.energy = 1.55 * direction.length
    light.angle = 0.0093
    sun = bpy.data.objects.new(light.name, light)
    scene.collection.objects.link(sun)
    sun.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    return sun


def world_bounds(obj: Object) -> list[Vector]:
    return [obj.matrix_world @ Vector(point) for point in obj.bound_box]


def millimetre_bounds(obj: Object) -> list[list[int]]:
    points = world_bounds(obj)
    return [
        [round(extrema(p[axis] for p in points) * 1000) for axis in range(3)]
        for extrema in (min, max)
    ]


def verify_lighting(
    scene: Scene, layout: Record, state: Record, parts: Record, sun: Object
) -> Record:
    direction = sun.matrix_world.to_quaternion() @ Vector((0, 0, -1))
    displacement = [round(-1000 * direction[i] / direction.z) for i in range(2)]
    assert displacement == state["d"]
    depsgraph = bpy.context.evaluated_depsgraph_get()

    def blocker(x_mm: float, y_mm: float) -> str | None:
        hit, _, _, _, obj, _ = scene.ray_cast(
            depsgraph,
            Vector((x_mm / 1000, y_mm / 1000, 0.002)),
            -direction,
        )
        return obj.name if hit else None

    tx, ty, h = state["ring"]
    sx, sy = landing([tx, ty], h - 2, displacement)
    rim_checks = [blocker(float(sx + sign * 180), float(sy)) for sign in (-1, 1)]
    center = blocker(float(sx), float(sy))
    screen = blocker(2200, -2100)
    shadow_post = landing(layout["post_base"], layout["post_height"] - 14, displacement)
    post = blocker(*(float(v) for v in shadow_post))
    if (
        rim_checks != [parts["target"].name] * 2
        or center is not None
        or screen != parts["screen"].name
    ):
        raise ValueError(
            f"Incorrect ring projection or contrasting screen shadow: {rim_checks}, {center}, {screen}"
        )
    if post not in (parts["post"].name, "Reference top cap"):
        raise ValueError(
            f"The shadow tip must be cast by the reference post, found {post}."
        )
    return {
        "solar_displacement_mm_per_m": displacement,
        "mesh_shadow_checks": {
            "rim": rim_checks,
            "hole": center,
            "screen": screen,
            "post": post,
        },
        "screen_box": millimetre_bounds(parts["screen"]),
        "post_box": millimetre_bounds(parts["post"]),
        "ring_box": millimetre_bounds(parts["target"]),
        "spare_box": millimetre_bounds(parts["spare"]),
        "plate_boxes": [millimetre_bounds(obj) for obj in parts["plates"]],
        "anchor_boxes": [millimetre_bounds(obj) for obj in parts["anchors"]],
    }


def courtyard(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    active: str | None = None
    scene: Scene | None = None
    states: dict[str, Record] = {}
    parts: Record = {}

    def prepare(capture: Capture) -> Scene:
        nonlocal active, scene, parts
        if active == capture.variant and scene is not None:
            return scene
        scene = g.scene()
        g.configure_render(
            scene, preset.width, preset.height, preset.threads, preset.samples
        )
        scene.render.image_settings.color_mode = "RGB"
        scene.cycles.denoiser = "OPENIMAGEDENOISE"
        scene.cycles.denoising_use_gpu = False
        detail = request.stage != "prototype"
        palette = {key: material(key, color, detail) for key, color in COLORS.items()}
        state = layout["states"][capture.variant]
        parts = work_court(scene, layout, state, palette, detail)
        dressed = request.extra_clutter or preset.background_clutter
        parts["spare"] = rig(scene, state, palette, dressed)
        if dressed:
            leaf_litter(scene, state, palette["leaf"])
        sun = sunlight(scene, state)
        bpy.context.view_layer.update()
        states[capture.variant] = verify_lighting(scene, layout, state, parts, sun)
        active = capture.variant
        return scene

    def inspect(scene: Scene, camera: Object, capture: Capture) -> Record:
        camera.data.sensor_fit = "HORIZONTAL"
        cropped = capture.view.id == 4
        scene.render.use_border = cropped
        scene.render.use_crop_to_border = cropped
        scene.render.border_min_y = 0.35 if cropped else 0.0
        if cropped:
            offset = layout["states"][capture.variant]["query_shift"] / 1000
            camera.location.y = capture.view.eye[1] + offset
        bpy.context.view_layer.update()
        bounds = [
            world_to_camera_view(scene, camera, v)
            for v in world_bounds(parts["target"])
        ]
        hidden = all(p.z <= 0 for p in bounds) or (
            all(p.z > 0 for p in bounds)
            and any(
                all(test(p) for p in bounds)
                for test in (
                    lambda p: p.y > 1.008,
                    lambda p: p.y < -0.008,
                    lambda p: p.x > 1.008,
                    lambda p: p.x < -0.008,
                )
            )
        )
        if not capture.private and not hidden:
            raise ValueError(f"The actual ring enters source view {capture.view.id}.")
        if capture.private and not any(
            0 < p.x < 1 and 0 < p.y < 1 and p.z > 0 for p in bounds
        ):
            raise ValueError("The private oracle should see the installed ring.")
        return {
            "direct_ring_excluded": hidden,
            "ring_ndc_bounds": [
                [min(p[i] for p in bounds), max(p[i] for p in bounds)] for i in range(3)
            ],
            "resolution": [scene.render.resolution_x, scene.render.resolution_y],
            "sensor_mm": camera.data.sensor_width,
            "crop_bottom_fraction": 0.35 if cropped else 0.0,
        }

    def finish(output: Path, captures: list[RenderedCapture]) -> Record:
        return {
            "authored_layout": layout,
            "rendered_geometry": states,
            "answers": {
                variant: answer(layout, state)
                for variant, state in layout["states"].items()
            },
            "source_capture_checks": {
                item.sha256: item.findings
                for item in captures
                if not item.capture.private
            },
            "solar_angle_radians": 0.0093,
            "unrelated_clutter": request.extra_clutter or preset.background_clutter,
        }

    return CaptureSession(prepare, inspect, finish_pool=finish)
