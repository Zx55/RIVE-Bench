"""Build the same metric pipe routes for the Blender visual and dressed stages."""

from pathlib import Path

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

from spatial_benchmark.assets.specs import ModelPlacement, SurfaceFinish
from spatial_benchmark.blender import assets, geometry as g
from spatial_benchmark.blender.objects import area, cube, cylinder
from spatial_benchmark.dataset.authoring.spec import (
    Capture,
    CaptureSession,
    Record,
    RenderedCapture,
    RenderRequest,
)
from spatial_benchmark.dataset.case import Point, RenderPreset
from spatial_benchmark.dataset.cases.case_037_greenhouse_bypass.layout import (
    CROSSINGS,
    verdict,
)

Object = bpy.types.Object
Scene = bpy.types.Scene
Material = bpy.types.Material


def barrel(name: str, a: Point, b: Point, radius: float, material: Material) -> Object:
    start, end = Vector(a), Vector(b)
    delta = end - start
    obj = cylinder(name, tuple((start + end) / 2), radius, delta.length, material)
    obj.rotation_euler = delta.to_track_quat("Z", "Y").to_euler()
    for face in obj.data.polygons:
        face.use_smooth = len(face.vertices) == 4
    return obj


def bend(name: str, p: Point, radius: float, material: Material) -> None:
    bpy.ops.mesh.primitive_uv_sphere_add(
        segments=20, ring_count=12, radius=radius, location=p
    )
    obj = bpy.context.object
    obj.name = name
    obj.data.materials.append(material)
    for face in obj.data.polygons:
        face.use_smooth = True


def tubes(
    name: str, points: list[Point], radius: float, material: Material
) -> list[Object]:
    result = [
        barrel(f"{name} segment {i}", a, b, radius, material)
        for i, (a, b) in enumerate(zip(points[:-1], points[1:], strict=True))
    ]
    for i, point in enumerate(points[1:-1], start=1):
        bend(f"{name} bend {i}", point, radius, material)
    return result


def fitting(
    x: float, y: float, z: float, name: str, mat: Material, tee: bool = False
) -> Object:
    directions = (
        ((-1, 0), (1, 0), (0, -1)) if tee else ((-1, 0), (1, 0), (0, -1), (0, 1))
    )
    body = cube(f"{name} connected body", (x, y, z), (0.135, 0.135, 0.132), mat, 0.028)
    for i, (dx, dy) in enumerate(directions):
        barrel(
            f"{name} neck {i}", (x, y, z), (x + dx * 0.16, y + dy * 0.16, z), 0.056, mat
        )
        barrel(
            f"{name} seated socket {i}",
            (x + dx * 0.124, y + dy * 0.124, z),
            (x + dx * 0.191, y + dy * 0.191, z),
            0.072,
            mat,
        )
    return body


def plate(
    scene: Scene,
    label: str,
    x: float,
    y: float,
    z: float,
    metal: Material,
    ink: Material,
    size: float,
) -> None:
    angle = 0.98
    location = (x, y - 0.018, z + 0.131)
    tab = cube(
        f"Plate {label}",
        location,
        (max(0.105, len(label) * size * 0.69 + 0.048), size + 0.046, 0.009),
        metal,
    )
    tab.rotation_euler.x = angle
    curve = bpy.data.curves.new(f"Raised text {label}", "FONT")
    curve.body, curve.align_x, curve.align_y = label, "CENTER", "CENTER"
    curve.size = size
    curve.extrude = 0.001
    text = bpy.data.objects.new(f"Text {label}", curve)
    scene.collection.objects.link(text)
    text.rotation_euler.x = angle
    text.location = (location[0], location[1] - 0.007, location[2] + 0.007)
    text.data.materials.append(ink)


def points(run: list[list[int]], z: int) -> list[Point]:
    return [(x / 1000, y / 1000, z / 1000) for x, y in run]


def build_network(
    scene: Scene, layout: Record, variant: str, palette: dict[str, Material]
) -> Record:
    z, high, radius = (
        layout[key] / 1000 for key in ("axis_mm", "over_mm", "radius_mm")
    )
    rise_outer, rise_inner = (
        layout[key] / 1000 for key in ("rise_outer_mm", "rise_inner_mm")
    )
    state = layout["states"][variant]
    pipe, socket, metal = (palette[key] for key in ("pipe", "socket", "metal"))
    axes = {}
    for name, run in layout["runs"].items():
        expanded = points(run, layout["axis_mm"])
        related = [
            (key, feature)
            for key, feature in layout["crossings"].items()
            if name == feature["lateral"]
        ]
        if related:
            first, last = expanded
            expanded = [first]
            for key, feature in related:
                x, y = (value / 1000 for value in feature["center"])
                joined = state["joins"][CROSSINGS.index(key)]
                rise = z if joined else high
                expanded.extend(
                    [
                        (x, y - rise_outer, z),
                        (x, y - rise_inner, rise),
                        (x, y + rise_inner, rise),
                        (x, y + rise_outer, z),
                    ]
                )
                if joined:
                    fitting(x, y, z, key, socket)
            expanded.append(last)
        axes[name] = tubes(name, expanded, radius, pipe)

    # Real part surfaces determine the local separation reported in the receipt.
    bpy.context.view_layer.update()
    crossing_record = {}
    for key, feature in layout["crossings"].items():
        _, y = [n / 1000 for n in feature["center"]]
        vertical = min(
            axes[feature["lateral"]], key=lambda obj: abs(obj.location.y - y)
        )
        horizontal = axes[feature["lower"]][0]
        bounds = [
            [
                min((obj.matrix_world @ Vector(p)).z for p in obj.bound_box),
                max((obj.matrix_world @ Vector(p)).z for p in obj.bound_box),
            ]
            for obj in (horizontal, vertical)
        ]
        crossing_record[key] = {
            "fitting": f"{key} connected body" in scene.objects,
            "axis_mm": [round(obj.location.z * 1000) for obj in (horizontal, vertical)],
            "axis_object": [horizontal.name, vertical.name],
            "vertical_gap_mm": round((bounds[1][0] - bounds[0][1]) * 1000),
        }

    fitting(*(n / 1000 for n in layout["tee"]), z, "Service tee", socket, tee=True)
    for y_mm in layout["spools"].values():
        y = y_mm / 1000
        left, right = (x / 1000 for x in layout["spool_x"])
        barrel("Removable pipe spool", (left, y, z), (right, y, z), radius * 1.06, pipe)
        for x in (left, right):
            barrel(
                "Union rubber seal", (x - 0.041, y, z), (x + 0.041, y, z), 0.063, socket
            )
            barrel(
                "Union hex sleeve", (x - 0.024, y, z), (x + 0.024, y, z), 0.076, metal
            )
        barrel(
            "Possible service tag mount",
            ((left + right) / 2, y, z),
            ((left + right) / 2, y, z + 0.095),
            0.015,
            metal,
        )
    target_y = layout["spools"][state["service"]] / 1000
    plate(
        scene,
        "SERVICE",
        sum(layout["spool_x"]) / 2000,
        target_y,
        z,
        palette["amber"],
        palette["ink"],
        0.083,
    )

    for name, (_, xy) in (layout["plates"] | layout["terminals"]).items():
        x, y = (n / 1000 for n in xy)
        is_number = name.isdigit()
        barrel(
            f"{name} plate mount",
            (x, y, z - 0.015),
            (x, y, z + 0.093),
            0.032 if is_number else 0.044,
            metal,
        )
        plate(
            scene,
            name,
            x,
            y,
            z,
            palette["paper"],
            palette["ink"],
            0.071 if is_number else 0.089,
        )
    for name, xy in layout["caps"].items():
        x, y = (n / 1000 for n in xy)
        barrel(name, (x, y, z - 0.03), (x, y, z + 0.038), 0.054, socket)
    return crossing_record


def build_surroundings(
    scene: Scene,
    request: RenderRequest,
    preset: RenderPreset,
    palette: dict[str, Material],
) -> None:
    detailed = request.stage != "prototype"
    if detailed and request.assets:
        assets.apply_finishes(
            request.assets,
            palette,
            (SurfaceFinish("floor", "concrete_floor_02", 2.2, 0.55),),
        )
    cube(
        "Continuous greenhouse floor",
        (6.0, -5.0, -0.08),
        (34, 33, 0.155),
        palette["floor"],
        0,
    )
    for x in range(-6, 19):
        cube(
            "Paver longitudinal seam",
            (x, -3.0, 0),
            (0.013, 28, 0.002),
            palette["seam"],
            0,
        )
    for y in range(-11, 10):
        cube(
            "Paver transverse seam", (6.0, y, 0), (29, 0.013, 0.002), palette["seam"], 0
        )

    for x, y in (
        (0.24, 0),
        (2.15, 0),
        (3.1, 0),
        (4.9, 0),
        (6.0, 0),
        (7.7, 0),
        (1.0, -1.7),
        (3.35, -1.7),
        (3.85, 1.65),
        (6.8, -1.29),
        (6.8, 1.6),
        (6.8, 2.7),
        (6.8, 5.4),
        (5.3, 4.15),
        (7.7, 4.15),
        (9.42, 4.15),
        (11.2, 4.15),
        (12.0, 4.15),
        (10.35, 3.0),
        (10.35, 5.58),
    ):
        cube(
            "Low galvanized pipe saddle",
            (x, y, 0.291),
            (0.045, 0.043, 0.582),
            palette["metal"],
        )
        cube(
            "Galvanized saddle foot",
            (x, y, 0.018),
            (0.12, 0.085, 0.036),
            palette["metal"],
        )

    if detailed:
        for x in (0.15, 3.15, 6.15, 9.15, 12.15, 15.15):
            cube(
                "Greenhouse glazed frame post",
                (x, 7.7, 1.6),
                (0.083, 0.083, 3.2),
                palette["metal"],
            )
            cube(
                "Greenhouse translucent panel",
                (x + 1.5, 7.81, 1.57),
                (2.91, 0.042, 2.94),
                palette["glass"],
            )
        for z in (0.18, 1.32, 3.03):
            cube(
                "Glass panel mullion",
                (7.66, 7.73, z),
                (15.1, 0.09, 0.056),
                palette["metal"],
            )

    if request.extra_clutter or preset.background_clutter:
        for x, y in (
            (0.1, 1.48),
            (2.46, 2.84),
            (5.28, 3.12),
            (8.35, 5.58),
            (12.3, 6.3),
        ):
            # The low trays sit off the manifold and its camera-to-cue corridors.
            cube(
                "Propagation tray",
                (x, y, 0.064),
                (0.52, 0.35, 0.125),
                palette["tray"],
                0.028,
            )
            for dx in (-0.175, 0, 0.175):
                for dy in (-0.071, 0.07):
                    cube(
                        "Seedling cell",
                        (x + dx, y + dy, 0.137),
                        (0.108, 0.106, 0.053),
                        palette["soil"],
                        0.013,
                    )
                    stem = barrel(
                        "Seedling stem",
                        (x + dx, y + dy, 0.14),
                        (x + dx + 0.029, y + dy, 0.275),
                        0.007,
                        palette["leaf"],
                    )
                    for sign in (-1, 1):
                        bpy.ops.mesh.primitive_uv_sphere_add(
                            segments=12,
                            ring_count=6,
                            radius=1,
                            location=(
                                stem.location.x + sign * 0.029,
                                stem.location.y,
                                0.257,
                            ),
                        )
                        leaf = bpy.context.object
                        leaf.name = "Seedling leaf"
                        leaf.scale = (0.051, 0.025, 0.014)
                        leaf.rotation_euler.y = sign * -0.32
                        leaf.data.materials.append(palette["leaf"])
        if request.assets is not None:
            assets.place_furnishing(
                request.assets,
                ModelPlacement(
                    "potted_plant_01", (11.4, 6.18), (0.44, 0.46, 0.78), 0.29
                ),
            )

    scene.world.use_nodes = True
    background = scene.world.node_tree.nodes.get("Background")
    background.inputs["Color"].default_value = (0.74, 0.83, 1.0, 1.0)
    background.inputs["Strength"].default_value = 0.60
    for x in (0, 4.5, 9, 13.5):
        for y in (-2.4, 3.4):
            area((x, y, 5.1), 5.0, 430)


def greenhouse(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    receipts: dict[str, Record] = {}
    current: str | None = None
    scene: Scene | None = None
    colors = {
        "floor": (0.32, 0.32, 0.29),
        "seam": (0.16, 0.17, 0.155),
        "pipe": (0.079, 0.192, 0.20),
        "socket": (0.058, 0.122, 0.128),
        "metal": (0.40, 0.416, 0.39),
        "paper": (0.89, 0.91, 0.78),
        "ink": (0.01, 0.013, 0.014),
        "amber": (0.88, 0.53, 0.108),
        "glass": (0.48, 0.60, 0.545),
        "tray": (0.092, 0.128, 0.08),
        "soil": (0.101, 0.057, 0.032),
        "leaf": (0.16, 0.41, 0.077),
    }

    def prepare(capture: Capture) -> Scene:
        nonlocal current, scene
        if scene is not None and current == capture.variant:
            return scene
        scene = g.scene()
        g.configure_render(
            scene, preset.width, preset.height, preset.threads, preset.samples
        )
        scene.render.image_settings.color_mode = "RGB"
        palette = {
            name: g.material(name, color, shader="diffuse")
            for name, color in colors.items()
        }
        receipts[capture.variant] = build_network(
            scene, layout, capture.variant, palette
        )
        build_surroundings(scene, request, preset, palette)
        current = capture.variant
        return scene

    def inspect(state: Scene, camera: Object, capture: Capture) -> Record:
        width, height = state.render.resolution_x, state.render.resolution_y
        projected = {}
        for obj in state.objects:
            if not obj.name.startswith(
                (
                    "Plate ",
                    "C1 connected",
                    "C2 connected",
                    "C3 connected",
                    "C4 connected",
                )
            ):
                continue
            uv = world_to_camera_view(state, camera, obj.matrix_world.translation)
            if uv.z > 0 and 0 < uv.x < 1 and 0 < uv.y < 1:
                projected[obj.name] = [round(uv.x * width), round((1 - uv.y) * height)]
        return {
            "width": width,
            "height": height,
            "projected_plate_and_joint_centers": projected,
        }

    def finish(output: Path, captures: list[RenderedCapture]) -> Record:
        return {
            "authored_layout": layout,
            "crossings": receipts,
            "answers": {variant: verdict(layout, variant) for variant in receipts},
            "background_props_added": request.extra_clutter
            or preset.background_clutter,
        }

    return CaptureSession(prepare, inspect, finish_pool=finish)
