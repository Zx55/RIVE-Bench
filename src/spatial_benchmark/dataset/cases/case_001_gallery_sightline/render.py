"""Blender scene and materials for the registered gallery layout."""

from itertools import product
from math import ceil, floor, pi
from pathlib import Path

import bpy
from mathutils import Vector

from spatial_benchmark.assets.specs import SurfaceFinish
from spatial_benchmark.blender import assets as visual_assets
from spatial_benchmark.blender import geometry as g
from spatial_benchmark.blender.objects import area, cube, cylinder
from spatial_benchmark.dataset.authoring.render import save_blend
from spatial_benchmark.dataset.authoring.spec import (
    Capture,
    CaptureSession,
    Record,
    RenderedCapture,
    RenderRequest,
)
from spatial_benchmark.dataset.case import RenderPreset
from spatial_benchmark.dataset.cases.case_001_gallery_sightline.case import focal_mm
from spatial_benchmark.dataset.cases.case_001_gallery_sightline.layout import (
    SIGHT_HEIGHT,
    TILE,
    WALL_HEIGHT,
)

Material = bpy.types.Material
Object = bpy.types.Object
Scene = bpy.types.Scene


def pbr(name: str, rgb: tuple[float, float, float], roughness: float = 0.7) -> Material:
    surface = bpy.data.materials.new(name)
    surface.diffuse_color = (*rgb, 1)
    surface.use_nodes = True
    shader = surface.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = (*rgb, 1)
    shader.inputs["Roughness"].default_value = roughness
    return surface


def materials(request: RenderRequest) -> dict[str, Material]:
    palette = {
        "floor": pbr("Honed sandstone", (0.32, 0.248, 0.166)),
        "floor-light": pbr("Pale honed sandstone", (0.36, 0.272, 0.181)),
        "floor-dark": pbr("Warm honed sandstone", (0.29, 0.220, 0.151)),
        "grout": pbr("Sandstone grout", (0.055, 0.043, 0.033)),
        "band": pbr("Pewter floor movement joint", (0.065, 0.137, 0.147), 0.39),
        "ceiling": pbr("Ceiling paint", (0.74, 0.71, 0.66)),
        "white": pbr("Matte ceramic test disc", (0.91, 0.91, 0.82), 0.45),
        "dot": pbr("Center point", (0.014, 0.019, 0.016), 0.55),
        "clip": pbr("Red spring clip", (0.78, 0.012, 0.009), 0.42),
        "edge": pbr("Oxidized steel", (0.19, 0.227, 0.22), 0.44),
        "clutter": pbr("Museum archive cases", (0.19, 0.145, 0.104), 0.57),
        "163-191-180": pbr("Diffuse laminated glass", (0.27, 0.49, 0.44), 0.24),
        "174-163-144": pbr("Mineral gallery walls", (0.53, 0.476, 0.396)),
        "130-139-133": pbr("Door panel powder coat", (0.166, 0.207, 0.190), 0.47),
        "249-144-55": pbr("Orange floor marker", (0.95, 0.18, 0.016), 0.57),
        "58-110-196": pbr("Blue floor marker", (0.018, 0.112, 0.55), 0.57),
        "90-161-96": pbr("Green floor marker", (0.033, 0.385, 0.080), 0.57),
        "83-88-82": pbr("Matte cast iron grate", (0.031, 0.039, 0.034), 0.88),
        "135-134-113": pbr("Grate raised wear strips", (0.165, 0.187, 0.169), 0.79),
        "155-88-169": pbr("Purple floor marker", (0.29, 0.044, 0.40), 0.57),
    }
    if request.assets is not None and request.stage != "prototype":
        plaster = g.material(
            "Mineral gallery walls", (0.53, 0.476, 0.396), shader="diffuse"
        )
        plaster.node_tree.nodes.get("Diffuse BSDF").inputs["Color"].default_value = (
            0.53,
            0.476,
            0.396,
            1,
        )
        palette["174-163-144"] = plaster
        visual_assets.apply_finishes(
            request.assets,
            palette,
            (SurfaceFinish("174-163-144", "white_plaster_02", 1.8, 0.15),),
        )
    return palette


def floor_tiles(layout: Record, scene: Scene, palette: dict[str, Material]) -> None:
    xmin, ymin = layout["floor_extent_tiles"][0]
    xmax, ymax = layout["floor_extent_tiles"][1]
    center = (TILE * (xmin + xmax) / 2, TILE * (ymin + ymax) / 2, -0.07)
    size = (TILE * (xmax - xmin), TILE * (ymax - ymin), 0.14)
    cube("Level foundation and grout", center, size, palette["grout"], 0)
    cube(
        "Continuous ceiling",
        (center[0], center[1], TILE * WALL_HEIGHT + 0.07),
        size,
        palette["ceiling"],
        0,
    )

    verts: list[tuple[float, float, float]] = []
    faces: list[tuple[int, int, int, int]] = []
    indices: list[int] = []
    gap = 0.013
    for i, j in product(range(floor(xmin), ceil(xmax)), range(floor(ymin), ceil(ymax))):
        x0, x1 = max(xmin, i + gap), min(xmax, i + 1 - gap)
        y0, y1 = max(ymin, j + gap), min(ymax, j + 1 - gap)
        if x0 >= x1 or y0 >= y1:
            continue
        corner = len(verts)
        faces.append((corner, corner + 1, corner + 2, corner + 3))
        verts.extend(
            (x * TILE, y * TILE, 0.003)
            for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))
        )
        indices.append((0, 1, 0, 2)[(3 * i + j) % 4])
    mesh = bpy.data.meshes.new("Half-metre square slabs")
    mesh.from_pydata(verts, [], faces)
    tiles = bpy.data.objects.new("Half-metre square slabs", mesh)
    scene.collection.objects.link(tiles)
    for key in ("floor", "floor-light", "floor-dark"):
        mesh.materials.append(palette[key])
    for face, index in zip(mesh.polygons, indices, strict=True):
        face.material_index = index

    staff_z = 0.006
    for row in range(-24, 19, 4):
        spans = [(xmin, xmax)] if row < 0 else [(xmin, -4.03), (18.30, xmax)]
        for side, (a, b) in enumerate(spans):
            cube(
                f"Four-course floor inlay {row} {side}",
                (TILE * (a + b) / 2, TILE * row, staff_z),
                (TILE * (b - a), 0.108, 0.004),
                palette["band"],
                0,
            )


def point_box(
    record: Record, prefix: str, index: int, palette: dict[str, Material]
) -> Object:
    lo, hi = record["lo"], record["hi"]
    center = tuple(TILE * (a + b) / 2 for a, b in zip(lo, hi, strict=True))
    size = tuple(TILE * (b - a) for a, b in zip(lo, hi, strict=True))
    color = record["color"]
    key = "-".join(str(x) for x in color)
    if key not in palette:
        normalized = tuple((x / 255) ** 1.52 for x in color)
        palette[key] = pbr(f"Gallery surface {key}", normalized)
    entity = record["feature"] or "shell"
    return cube(f"{prefix} {entity} {index}", center, size, palette[key], 0)


def display_face(record: Record, clip_row: int, palette: dict[str, Material]) -> None:
    face = record["feature"]
    row = int(face.removeprefix("front").removeprefix("back"))
    back = face.startswith("back")
    surface = record["hi"][0] if back else record["lo"][0]
    orientation = 1 if back else -1
    xyz = (TILE * surface + orientation * 0.004, TILE * row, TILE * SIGHT_HEIGHT)
    name = f"{face} white ceramic"
    disc = cylinder(name, xyz, 0.44 * TILE, 0.008, palette["white"])
    disc.rotation_euler.y = pi / 2
    dot = cylinder(
        f"{face} sight center",
        (xyz[0] + orientation * 0.0041, xyz[1], xyz[2]),
        0.040 * TILE,
        0.002,
        palette["dot"],
    )
    dot.rotation_euler.y = pi / 2
    if back and row == clip_row:
        cube(
            "Rear red spring clip",
            (xyz[0] + 0.014, xyz[1] + 0.147, xyz[2] + 0.14),
            (0.030, 0.095, 0.152),
            palette["clip"],
            0.015,
        )


def lights(scene: Scene, palette: dict[str, Material], detailed: bool) -> None:
    scene.world.use_nodes = True
    background = scene.world.node_tree.nodes.get("Background")
    background.inputs["Color"].default_value = (0.71, 0.79, 0.92, 1)
    background.inputs["Strength"].default_value = 0.23
    points = [
        *product((-0.8, 2.35, 4.4, 7.2, 8.62), (1, 4.5, 8)),
        *product((-5.9, -3.7), (-7.2, -4.5, -1.5, 2.45)),
        *product((-0.5, 3.8, 8.6), (-10.75, -7.2)),
        *product((12.15, 15.0), (-7, -3.4, 0.35, 3.2, 6.6)),
        (9.92, 2.8),
        (9.92, 6.8),
    ]
    for index, (x, y) in enumerate(points):
        lamp = area((x, y, 3.04), 1.18, 78 if x < 9.2 else 88)
        lamp.name = f"Ceiling softbox {index + 1}"
        lamp.data.color = (1, 0.93, 0.82)
        if detailed:
            cube(
                f"Recessed fixture {index + 1}",
                (x, y, 3.134),
                (0.81, 0.43, 0.026),
                palette["edge"],
                0.008,
            )


def gallery_fittings(palette: dict[str, Material]) -> None:
    """Dress the public sidewalls with shallow, repeated framed color studies."""
    colors = [
        pbr("Print red ochre", (0.49, 0.10, 0.048)),
        pbr("Print ultramarine", (0.036, 0.098, 0.24)),
        pbr("Print muted mustard", (0.57, 0.37, 0.055)),
        pbr("Print unbleached paper", (0.65, 0.62, 0.52)),
    ]
    for wall, direction in ((0.055, 1), (8.945, -1)):
        for group, x in enumerate((-0.65, 1.62, 4.15, 5.15, 7.6)):
            z = 1.72
            cube(
                f"Color study frame {wall} {group}",
                (x, wall, z),
                (0.51, 0.07, 0.65),
                palette["edge"],
                0.009,
            )
            canvas = wall + direction * 0.039
            cube(
                f"Color study board {wall} {group}",
                (x, canvas, z),
                (0.463, 0.009, 0.597),
                colors[3],
                0.003,
            )
            for i in range(3):
                cube(
                    f"Pigment field {wall} {group} {i}",
                    (
                        x + 0.11 * (i - 1),
                        canvas + direction * 0.007,
                        z + 0.065 * (i - 1),
                    ),
                    (0.099, 0.004, 0.32 - 0.065 * i),
                    colors[(group + i) % 3],
                    0,
                )


def clutter(layout: Record, palette: dict[str, Material]) -> None:
    for prop in layout["background_exhibit_props"]:
        name = prop["name"]
        x, y, z = prop["center"]
        w, d, h = prop["size"]
        cube(name, (x, y, z), (w, d, h), palette["clutter"], 0.018)
        for offset in (-0.25, 0.25):
            cube(
                f"{name} metal edge",
                (x + offset * w, y, z + 0.44 * h),
                (0.035, d + 0.012, 0.033),
                palette["edge"],
                0.004,
            )


def build_gallery(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    detailed = request.stage != "prototype"
    scene = g.scene()
    g.configure_render(
        scene, preset.width, preset.height, preset.threads, preset.samples
    )
    scene.render.image_settings.color_mode = "RGB"
    scene.cycles.max_bounces = 5
    scene.cycles.diffuse_bounces = 3
    scene.view_settings.exposure = 0.08
    palette = materials(request)
    floor_tiles(layout, scene, palette)
    lights(scene, palette, detailed)
    if detailed:
        gallery_fittings(palette)
    if request.extra_clutter:
        clutter(layout, palette)

    active = ""
    variant_objects: list[Object] = []

    def prepare_capture(capture: Capture) -> Scene:
        nonlocal active, variant_objects
        variant = layout["variants"][capture.variant]
        if active != capture.variant:
            for obj in variant_objects:
                bpy.data.objects.remove(obj, do_unlink=True)
            shared_objects = set(scene.objects)
            for index, record in enumerate(variant["boxes"]):
                point_box(record, capture.variant, index, palette)
                if record["feature"].startswith(("front", "back")):
                    display_face(record, variant["state"]["clip_y"], palette)
            variant_objects = list(set(scene.objects) - shared_objects)
            active = capture.variant

        view = capture.view
        pose = variant["cameras"][view.id - 1]
        eye = Vector(tuple(TILE * value for value in pose["eye"]))
        look = Vector(tuple(TILE * value for value in pose["aim"]))
        camera = scene.objects.get(view.name)
        if camera is None:
            camera = g.perspective(tuple(eye), tuple(look), focal_mm(pose["fov"]))
            camera.name = view.name
        else:
            camera.location = eye
            camera.rotation_euler = (look - eye).to_track_quat("-Z", "Y").to_euler()
            camera.data.lens = focal_mm(pose["fov"])
        return scene

    def finish_pool(output: Path, captures: list[RenderedCapture]) -> Record:
        if detailed:
            first = captures[0].capture
            prepare_capture(first)
            scene.camera = scene.objects[first.view.name]
            scene.render.filepath = "//preview.png"
            save_blend(output / "private/gallery.blend")
        return {
            "authored_layout": layout,
            "background_props_added": request.extra_clutter,
            **{
                name: {"answer": value["answer"]}
                for name, value in layout["variants"].items()
            },
        }

    return CaptureSession(prepare_capture, finish_pool=finish_pool)
