"""Blender scene hook for the office corridor and its paired appearance stages."""

from math import ceil, floor
from pathlib import Path

import bpy
from bpy_extras.object_utils import world_to_camera_view

from spatial_benchmark.assets.specs import ModelPlacement, SurfaceFinish
from spatial_benchmark.blender import assets as visual_assets
from spatial_benchmark.blender import geometry as g
from spatial_benchmark.blender.materials import wood_material
from spatial_benchmark.blender.objects import area, cube
from spatial_benchmark.dataset.authoring.render import save_blend
from spatial_benchmark.dataset.authoring.spec import (
    Capture,
    CaptureSession,
    Record,
    RenderedCapture,
    RenderRequest,
)
from spatial_benchmark.dataset.case import RenderPreset
from spatial_benchmark.dataset.cases.case_005_service_corridor.fixtures import (
    carts,
    furnishings,
)
from spatial_benchmark.dataset.cases.case_005_service_corridor.clearance import (
    check_world,
)

Material = bpy.types.Material
Object = bpy.types.Object
Scene = bpy.types.Scene

COLORS = {
    "wall": (0.67, 0.63, 0.55),
    "blue-wall": (0.30, 0.42, 0.49),
    "warm-wall": (0.57, 0.43, 0.31),
    "floor": (0.43, 0.40, 0.33),
    "floor-light": (0.48, 0.45, 0.39),
    "floor-dark": (0.34, 0.34, 0.31),
    "grout": (0.20, 0.19, 0.17),
    "shelf": (0.39, 0.32, 0.22),
    "wood": (0.40, 0.27, 0.16),
    "cabinet": (0.30, 0.39, 0.42),
    "counter": (0.39, 0.45, 0.31),
    "locker": (0.32, 0.37, 0.36),
    "console": (0.31, 0.25, 0.20),
    "ivory": (0.73, 0.69, 0.60),
    "metal": (0.32, 0.34, 0.36),
    "rubber": (0.045, 0.046, 0.043),
    "cart": (0.12, 0.20, 0.25),
    "yellow": (0.86, 0.47, 0.019),
    "blue": (0.020, 0.11, 0.65),
    "neutral": (0.23, 0.25, 0.26),
    "parcels": (0.53, 0.36, 0.19),
    "red": (0.39, 0.105, 0.072),
    "green": (0.13, 0.24, 0.10),
}


def materials(realistic: bool) -> dict[str, Material]:
    result = {
        name: g.material(name, color, shader="diffuse")
        for name, color in COLORS.items()
    }
    if realistic:
        result["wood"] = wood_material()
    return result


def floor_grid(layout: Record, scene: Scene, palette: dict[str, Material]) -> None:
    """Clip a single registered 30 cm grid to each floor region."""
    pitch = layout["tile_spacing"]
    vertices = []
    faces = []
    shades = []
    gap = 0.004
    for region in layout["regions"]:
        (x0, y0), (x1, y1) = region["corners"]
        for i in range(floor(x0 / pitch), ceil(x1 / pitch)):
            for j in range(floor(y0 / pitch), ceil(y1 / pitch)):
                left, right = max(x0, i * pitch + gap), min(x1, (i + 1) * pitch - gap)
                low, high = max(y0, j * pitch + gap), min(y1, (j + 1) * pitch - gap)
                if right <= left or high <= low:
                    continue
                corner = len(vertices)
                vertices.extend(
                    (
                        (left, low, 0.003),
                        (right, low, 0.003),
                        (right, high, 0.003),
                        (left, high, 0.003),
                    )
                )
                faces.append(tuple(range(corner, corner + 4)))
                shade = (0, 0, 0, 0, 1, 2)[(i * 13 + j * 17) % 6]
                if region["id"] == "stockroom" and i == -8:
                    shade = 3
                shades.append(shade)
    mesh = bpy.data.meshes.new("Registered square tiles")
    mesh.from_pydata(vertices, [], faces)
    obj = bpy.data.objects.new("Registered square tiles", mesh)
    scene.collection.objects.link(obj)
    for key in ("floor", "floor-light", "floor-dark", "blue-wall"):
        obj.data.materials.append(palette[key])
    for face, shade in zip(mesh.polygons, shades, strict=True):
        face.material_index = shade


def visibility(scene: Scene, camera: Object, objects: list[Object]) -> list[str]:
    """Record center-face visibility witnesses in the evaluated camera."""
    graph = bpy.context.evaluated_depsgraph_get()
    eye = camera.matrix_world.translation
    visible = []
    for obj in objects:
        point = obj.matrix_world.translation
        uv = world_to_camera_view(scene, camera, point)
        if uv.z <= 0 or not (0.015 < uv.x < 0.985 and 0.015 < uv.y < 0.985):
            continue
        delta = point - eye
        hit, _, _, _, first, _ = scene.ray_cast(
            graph, eye, delta.normalized(), distance=delta.length + 0.01
        )
        if hit and first == obj:
            visible.append(obj.name)
    return visible


def build_scene(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    detail = request.stage != "prototype"
    scene = g.scene()
    g.configure_render(
        scene, preset.width, preset.height, preset.threads, preset.samples
    )
    scene.render.use_stamp_camera = False
    scene.render.image_settings.color_mode = "RGB"
    palette = materials(detail)
    if detail and request.assets is not None:
        visual_assets.apply_finishes(
            request.assets,
            palette,
            (
                SurfaceFinish("wall", "white_plaster_02", 1.6, 0.24),
                SurfaceFinish("floor", "concrete_floor_02", 0.95, 0.16),
            ),
        )
    scene.world.use_nodes = True
    background = scene.world.node_tree.nodes.get("Background")
    background.inputs["Color"].default_value = (0.73, 0.81, 0.95, 1)
    background.inputs["Strength"].default_value = 0.54

    for box in layout["boxes"]:
        name, kind = box["id"], box["kind"]
        if kind in {"floor", "wall"}:
            color = "grout" if kind == "floor" else "wall"
            if name.startswith(("copy-elbow", "copy-clearance", "records-lobby")):
                color = "blue-wall"
            elif name.startswith(("kitchen-clearance", "utility-lobby")):
                color = "warm-wall"
            cube(name, box["center"], box["size"], palette[color], 0)
        else:
            furnishings(box, palette, detail)
    floor_grid(layout, scene, palette)
    for index, y in enumerate(layout["parking_bars"]):
        cube(
            f"Parking bay bar {index + 1}",
            (0, y, 0.004),
            (2.48, 0.018, 0.002),
            palette["metal"],
            0,
        )

    for region in layout["regions"]:
        (x0, y0), (x1, y1) = region["corners"]
        x, y = (x0 + x1) / 2, (y0 + y1) / 2
        if region["id"] == "stockroom":
            for offset in (-1.5, 1.35):
                area((x, y + offset, 2.66), 2.45, 215)
        elif region["id"] == "copy-room":
            for offset in (-1.10, 1.10):
                area((x + offset, y, 2.66), 1.60, 180)
        else:
            area((x, y, 2.66), 1.80, 180)
        if detail:
            cube(
                f"{region['id']}-ceiling",
                (x, y, 2.86),
                (x1 - x0, y1 - y0, 0.12),
                palette["ivory"],
                0,
            )

    badges, handles = carts(layout, palette, detail)
    if request.extra_clutter:
        for prop in layout["background_props"]:
            if prop["kind"] == "plant" and request.assets is not None:
                visual_assets.place_furnishing(
                    request.assets,
                    ModelPlacement(
                        "potted_plant_01",
                        tuple(prop["center"][:2]),
                        tuple(prop["size"]),
                        0.38,
                    ),
                )
            else:
                furnishings(prop, palette, detail)

    def prepare_capture(capture: Capture) -> Scene:
        for color, name in layout["badges"][capture.variant].items():
            obj = badges[name]
            material = palette[color]
            if obj.data.materials[0] != material:
                obj.data.materials[0] = material
        return scene

    def inspect_capture(scene: Scene, camera: Object, capture: Capture) -> Record:
        return {
            "badge_witnesses": visibility(scene, camera, list(badges.values())),
            "handle_face_witnesses": visibility(
                scene, camera, [obj for group in handles.values() for obj in group]
            ),
        }

    def finish_pool(output: Path, captures: list[RenderedCapture]) -> Record:
        if detail:
            first = captures[0].capture
            prepare_capture(first)
            scene.camera = scene.objects[first.view.name]
            scene.render.filepath = "//preview.png"
            save_blend(output / "private/room.blend")
        return {
            "authored_layout": layout,
            "route_verdicts": check_world(layout, request.extra_clutter),
            "background_props_added": request.extra_clutter,
        }

    return CaptureSession(prepare_capture, inspect_capture, finish_pool=finish_pool)
