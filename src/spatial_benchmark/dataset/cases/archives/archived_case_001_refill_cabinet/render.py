"""Build and audit the cabinet photographs in Blender."""

from collections.abc import Iterable
from pathlib import Path

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

from spatial_benchmark.assets.specs import SurfaceFinish
from spatial_benchmark.blender import assets, geometry as g
from spatial_benchmark.blender.objects import area, cube, cylinder
from spatial_benchmark.dataset.authoring.render import save_blend
from spatial_benchmark.dataset.authoring.spec import (
    Capture,
    CaptureSession,
    Record,
    RenderedCapture,
    RenderRequest,
)
from spatial_benchmark.dataset.case import Point, RenderPreset
from spatial_benchmark.dataset.cases.archives.archived_case_001_refill_cabinet.layout import (
    centres,
    world_verdicts,
)

Object = bpy.types.Object
Material = bpy.types.Material
Scene = bpy.types.Scene
Palette = dict[str, Material]

COLORS = {
    "wall": (0.67, 0.65, 0.55),
    "tile": (0.40, 0.34, 0.26),
    "tile-light": (0.43, 0.37, 0.29),
    "tile-dark": (0.37, 0.31, 0.24),
    "grout": (0.18, 0.16, 0.129),
    "panel": (0.155, 0.237, 0.213),
    "frame": (0.085, 0.128, 0.116),
    "rust-red": (0.39, 0.116, 0.063),
    "inside": (0.042, 0.058, 0.052),
    "canister": (0.173, 0.202, 0.181),
    "handle": (0.69, 0.625, 0.49),
    "ivory": (0.77, 0.681, 0.51),
    "blue": (0.014, 0.125, 0.62),
    "marker": (0.82, 0.386, 0.057),
    "ink": (0.040, 0.029, 0.019),
    "steel": (0.26, 0.28, 0.26),
}


def panel(
    name: str, low: Point, high: Point, material: Material, bevel: float = 0.0
) -> Object:
    centre = tuple((a + b) / 2 for a, b in zip(low, high, strict=True))
    size = tuple(b - a for a, b in zip(low, high, strict=True))
    return cube(name, centre, size, material, bevel)


def text(
    name: str,
    message: str,
    position: Point,
    size: float,
    material: Material,
    facing_wall: bool = False,
) -> Object:
    bpy.ops.object.text_add(location=position)
    obj = bpy.context.object
    obj.name = name
    obj.data.body = message
    obj.data.align_x = "CENTER"
    obj.data.align_y = "CENTER"
    obj.data.size = size
    obj.data.materials.append(material)
    if facing_wall:
        obj.rotation_euler.x = 1.57079632679
    return obj


def floor(layout: Record, scene: Scene, palette: Palette) -> None:
    panel(
        "Floor grout bed", (-3.15, -4.95, -0.10), (3.15, 0.8, -0.004), palette["grout"]
    )
    pitch_x, pitch_y = layout["tiles_xy"]
    vertices = []
    faces = []
    shades = []
    for i in range(-7, 7):
        for j in range(-8, 2):
            x0 = i * pitch_x + 0.004
            x1 = (i + 1) * pitch_x - 0.004
            y0 = j * pitch_y + 0.005
            y1 = (j + 1) * pitch_y - 0.005
            corner = len(vertices)
            vertices.extend([(x0, y0, 0), (x1, y0, 0), (x1, y1, 0), (x0, y1, 0)])
            faces.append(tuple(range(corner, corner + 4)))
            shades.append((0, 1, 0, 0, 2, 0)[(i * 13 + j * 17) % 6])
    mesh = bpy.data.meshes.new("Quarry tile grid")
    mesh.from_pydata(vertices, [], faces)
    tiles = bpy.data.objects.new("Quarry tile grid", mesh)
    scene.collection.objects.link(tiles)
    for name in ("tile", "tile-light", "tile-dark"):
        mesh.materials.append(palette[name])
    for face, shade in zip(mesh.polygons, shades, strict=True):
        face.material_index = shade


def room(layout: Record, scene: Scene, palette: Palette, detailed: bool) -> None:
    floor(layout, scene, palette)
    panel("Back wall", (-3.15, 0.76, 0), (3.15, 0.88, 2.7), palette["wall"])
    panel("Left wall", (-3.25, -4.95, 0), (-3.15, 0.88, 2.70), palette["wall"])
    panel("Right wall", (3.15, -4.95, 0), (3.25, 0.88, 2.70), palette["wall"])
    if detailed:
        panel(
            "Rubber wall base", (-3.15, 0.734, 0), (3.15, 0.76, 0.12), palette["frame"]
        )


def background_props(palette: Palette) -> None:
    sheet = palette["ivory"]
    metal = palette["steel"]
    panel(
        "Refill instruction plate",
        (-0.69, 0.738, 1.92),
        (0.69, 0.758, 2.176),
        sheet,
        0.008,
    )
    text(
        "Station heading",
        "LAUNDRY REFILL STATION",
        (0, 0.737, 2.09),
        0.078,
        palette["ink"],
        True,
    )
    text(
        "Station subline",
        "AUTHORIZED STAFF  /  KEEP CABINET CLOSED",
        (0, 0.737, 1.989),
        0.027,
        palette["ink"],
        True,
    )
    cylinder("Wall conduit", (2.08, 0.70, 1.55), 0.018, 2.03, metal)
    panel("Wall junction", (1.99, 0.643, 1.208), (2.175, 0.75, 1.382), metal, 0.009)
    for z in (0.62, 1.74, 2.32):
        panel(
            f"Conduit clamp {z}",
            (2.038, 0.679, z),
            (2.122, 0.755, z + 0.025),
            metal,
            0.006,
        )
    panel(
        "Shelf above cabinet", (1.20, 0.454, 1.943), (2.04, 0.76, 1.967), metal, 0.006
    )
    for i, x in enumerate((1.34, 1.54, 1.745)):
        panel(
            f"Folded cloth stack {i + 1}",
            (x, 0.56, 1.969),
            (x + 0.175, 0.72, 2.027 + 0.014 * i),
            sheet,
            0.014,
        )


def cabinet(layout: Record, palette: Palette, detailed: bool) -> None:
    (left, front, ground), (right, back, top) = layout["cabinet"]
    dark = palette["frame"]
    door = palette["panel"]
    d = layout["door_depth"]
    edge = 0.003 if detailed else 0.0
    panel(
        "Russet left end stile",
        (left, front, 0.04),
        (left + 0.09, back, top),
        palette["rust-red"],
        edge,
    )
    panel(
        "Charcoal right end stile",
        (right - 0.09, front, 0.04),
        (right, back, top),
        dark,
        edge,
    )
    panel(
        "Cabinet back",
        (left + 0.09, back - 0.06, 0.04),
        (right - 0.09, back, top),
        palette["inside"],
    )
    panel(
        "Cabinet top",
        (left + 0.09, front, top - 0.04),
        (right - 0.09, back, top),
        dark,
        edge,
    )
    panel("Cabinet toe kick", (left, front + 0.06, ground), (right, back, 0.115), dark)
    for index, x in enumerate(layout["bay_dividers_x"][1:-1], 1):
        panel(
            f"Bay divider {index}",
            (x - 0.016, front, 0.115),
            (x + 0.016, back - 0.04, top - 0.04),
            dark,
        )
    width = layout["aperture_width"] / 2
    lower0, lower1 = layout["handle_aperture_z"]
    upper0, upper1 = layout["cap_aperture_z"]
    for index, x in enumerate(centres(layout), 1):
        panel(
            f"Bay {index} shelf",
            (x - 0.42, 0.067, 0.208),
            (x + 0.42, back - 0.06, 0.25),
            dark,
        )
        strips = [
            (x - 0.427, x - width, 0.115, top - 0.04),
            (x + width, x + 0.427, 0.115, top - 0.04),
            (x - width, x + width, 0.115, lower0),
            (x - width, x + width, lower1, upper0),
            (x - width, x + width, upper1, top - 0.04),
        ]
        for part, (x0, x1, z0, z1) in enumerate(strips, 1):
            panel(
                f"Bay {index} door panel {part}",
                (x0, front, z0),
                (x1, front + d, z1),
                door,
                edge,
            )
        if detailed:
            for height in (0.37, 1.26, 1.61):
                panel(
                    f"Bay {index} hinge {height}",
                    (x - 0.373, -0.011, height),
                    (x - 0.342, 0.004, height + 0.064),
                    dark,
                    0.006,
                )
            panel(
                f"Bay {index} latch plate",
                (x + 0.342, -0.015, 0.995),
                (x + 0.395, 0.004, 1.074),
                dark,
                0.007,
            )


def canister(
    index: int, x: float, layout: Record, scene: Scene, palette: Palette, detailed: bool
) -> tuple[Object, list[Object], list[Object]]:
    yf, yb = layout["canister_body_y"]
    zb, zt = layout["canister_body_z"]
    profiles = (
        (0.228, yf + 0.018, yb - 0.018, zb),
        (0.248, yf, yb, zb + 0.06),
        (0.248, yf, yb, zt - 0.17),
        (0.111, yf + 0.04, yb - 0.08, zt),
    )
    vertices = []
    for w, y0, y1, z in profiles:
        vertices.extend(
            [(x - w, y0, z), (x + w, y0, z), (x + w, y1, z), (x - w, y1, z)]
        )
    faces = [(3, 2, 1, 0), (12, 13, 14, 15)]
    for row in range(3):
        for side in range(4):
            next_side = (side + 1) % 4
            faces.append(
                (
                    4 * row + side,
                    4 * row + next_side,
                    4 * row + 4 + next_side,
                    4 * row + 4 + side,
                )
            )
    name = f"Bay {index} canister"
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(vertices, [], faces)
    body = bpy.data.objects.new(name, mesh)
    scene.collection.objects.link(body)
    mesh.materials.append(palette["canister"])
    if detailed:
        bevel = body.modifiers.new("Molded shoulders", "BEVEL")
        bevel.width = 0.034
        bevel.segments = 4
        body.modifiers.new("Weighted normals", "WEIGHTED_NORMAL")

    z0, z1 = layout["cap_z"]
    cap = cylinder(
        f"{name} cap",
        (x, layout["cap_y"], (z1 + z0) / 2),
        layout["cap_radius"],
        z1 - z0,
        palette["blue"],
    )
    if detailed:
        bevel = cap.modifiers.new("Rounded cap edges", "BEVEL")
        bevel.width = 0.005
        bevel.segments = 3
        cap.modifiers.new("Weighted normals", "WEIGHTED_NORMAL")

    y, z = layout["handle_y"], layout["handle_z"]
    bpy.ops.mesh.primitive_torus_add(
        align="WORLD",
        location=(x, y, z),
        rotation=(1.57079632679, 0, 0),
        major_radius=layout["loop_major_radius"],
        minor_radius=layout["loop_minor_radius"],
    )
    loop = bpy.context.object
    loop.name = f"{name} round pull"
    loop.data.materials.append(palette["handle"])
    for face in loop.data.polygons:
        face.use_smooth = True
    support = panel(
        f"{name} round pull mount",
        (x - 0.029, y, z - 0.149),
        (x + 0.029, yf + 0.01, z - 0.102),
        palette["handle"],
        0.009 if detailed else 0,
    )
    bar = panel(
        f"{name} horizontal pull",
        (x - 0.142, y - 0.025, z - 0.028),
        (x + 0.142, y + 0.019, z + 0.028),
        palette["handle"],
        0.012 if detailed else 0,
    )
    ends = [
        panel(
            f"{name} bar mount {offset:+.2f}",
            (x + offset - 0.019, y, z - 0.024),
            (x + offset + 0.019, yf + 0.01, z + 0.024),
            palette["handle"],
            0.008 if detailed else 0,
        )
        for offset in (-0.11, 0.11)
    ]
    return cap, [loop, support], [bar, *ends]


def in_frame(scene: Scene, camera: Object, point: Vector) -> bool:
    uv = world_to_camera_view(scene, camera, point)
    return uv.z > 0 and 0.008 < uv.x < 0.992 and 0.008 < uv.y < 0.992


def visible(scene: Scene, camera: Object, obj: Object, point: Vector) -> bool:
    if not in_frame(scene, camera, point):
        return False
    eye = camera.matrix_world.translation
    delta = point - eye
    graph = bpy.context.evaluated_depsgraph_get()
    hit, _, _, _, first, _ = scene.ray_cast(
        graph, eye, delta.normalized(), distance=delta.length + 0.005
    )
    return hit and first == obj


def outside_frame(scene: Scene, camera: Object, obj: Object) -> float:
    projected = [
        world_to_camera_view(scene, camera, obj.matrix_world @ Vector(point))
        for point in obj.bound_box
    ]
    return max(-max(p.y for p in projected), min(p.y for p in projected) - 1)


def marker_receipt(markers: dict[str, tuple[Object, Object]]) -> Record:
    return {
        letter: {
            "xy_mm": [round(1000 * coordinate) for coordinate in disk.location[:2]],
            "radius_mm": round(500 * disk.dimensions.x),
        }
        for letter, (disk, _) in markers.items()
    }


def set_hidden(objects: Iterable[Object], hidden: bool) -> None:
    for obj in objects:
        obj.hide_render = hidden
        obj.hide_viewport = hidden


def photograph_lighting(scene: Scene) -> None:
    scene.world.use_nodes = True
    ambient = scene.world.node_tree.nodes.get("Background")
    ambient.inputs["Color"].default_value = (0.77, 0.83, 0.94, 1)
    ambient.inputs["Strength"].default_value = 0.39
    for xyz, target, size, energy in (
        ((-1.45, -2.4, 2.58), (-0.75, 0.12, 0.90), 2.4, 380),
        ((1.95, -1.65, 2.54), (0.95, 0.15, 0.84), 1.8, 270),
    ):
        light = area(xyz, size, energy)
        light.rotation_euler = (
            (Vector(target) - light.location).to_track_quat("-Z", "Y").to_euler()
        )


def assemble(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    scene = g.scene()
    g.configure_render(
        scene, preset.width, preset.height, preset.threads, preset.samples
    )
    scene.render.image_settings.color_mode = "RGB"
    scene.cycles.max_bounces = 1
    scene.cycles.diffuse_bounces = 0
    scene.cycles.glossy_bounces = 0
    detailed = request.stage != "prototype"
    palettes = {
        name: g.material(name, color, shader="diffuse")
        for name, color in COLORS.items()
    }
    if detailed and request.assets is not None:
        assets.apply_finishes(
            request.assets,
            palettes,
            (
                SurfaceFinish("wall", "white_plaster_02", 1.4, 0.23),
                SurfaceFinish("tile", "concrete_floor_02", 0.65, 0.12),
                SurfaceFinish("tile-light", "concrete_floor_02", 0.65, 0.12),
                SurfaceFinish("tile-dark", "concrete_floor_02", 0.65, 0.12),
            ),
        )
    room(layout, scene, palettes, detailed)
    cabinet(layout, palettes, detailed)
    if request.extra_clutter:
        background_props(palettes)
    photograph_lighting(scene)
    vessels = [
        canister(i, x, layout, scene, palettes, detailed)
        for i, x in enumerate(centres(layout), 1)
    ]
    markers = {}
    for letter in "ABCD":
        disk = cylinder(
            f"Floor marker {letter}",
            (0, 0, 0),
            layout["marker_radius"],
            0.002,
            palettes["marker"],
        )
        label = text(
            f"Floor marker {letter} stamp",
            letter,
            (0, 0, 0.0012),
            0.186,
            palettes["ink"],
        )
        markers[letter] = (disk, label)

    def prepare_capture(capture: Capture) -> Scene:
        source = layout["variants"][capture.variant]
        scene.render.resolution_y = (
            round(preset.width * 548 / 1360) if capture.view.id == 3 else preset.height
        )
        for (cap, loop, bar), blue, round_pull in zip(
            vessels, source["blue_caps"], source["round_handles"], strict=True
        ):
            cap.data.materials[0] = palettes["blue" if blue else "ivory"]
            set_hidden(loop, not round_pull)
            set_hidden(bar, round_pull)
        for letter, (x, y) in source["markers"].items():
            disk, label = markers[letter]
            disk.location.x, disk.location.y = x, y
            label.location.x, label.location.y = x, y
        return scene

    def inspect_capture(scene: Scene, camera: Object, capture: Capture) -> Record:
        target_band = {1: "caps", 2: "handles", 3: "markers"}[capture.view.id]
        source = layout["variants"][capture.variant]
        by_band = {"caps": [], "handles": [], "markers": []}
        witness = {"caps": [], "handles": [], "markers": []}
        for (cap, loop, bar), round_pull in zip(
            vessels, source["round_handles"], strict=True
        ):
            by_band["caps"].append(cap)
            witness["caps"].append((cap, cap.location))
            handle = loop if round_pull else bar
            by_band["handles"].extend(handle)
            delta = (
                Vector((0, 0, layout["loop_major_radius"])) if round_pull else Vector()
            )
            witness["handles"].append((handle[0], handle[0].location + delta))
        for disk, label in markers.values():
            by_band["markers"].extend((disk, label))
            witness["markers"].append(
                (disk, disk.location + Vector((0.095, 0, layout["marker_top_z"])))
            )
        hits = [
            obj.name
            for obj, point in witness[target_band]
            if visible(scene, camera, obj, point)
        ]
        guards = {
            band: round(min(outside_frame(scene, camera, obj) for obj in objects), 6)
            for band, objects in by_band.items()
            if band != target_band
        }
        if len(hits) != 4 or min(guards.values()) <= 0.006:
            raise ValueError(
                f"{capture.variant} Image {capture.view.id} has unresolved cue visibility: {hits}, {guards}"
            )
        return {
            "in_frame_band": target_band,
            "mesh_ray_witnesses": hits,
            "other_band_frustum_clearances": guards,
            "evaluated_markers": marker_receipt(markers),
            "cue_mesh_bounds_mm": {
                band: {
                    obj.name: [
                        [round(1000 * f) for f in obj.matrix_world @ Vector(point)]
                        for point in obj.bound_box
                    ]
                    for obj in objects
                }
                for band, objects in by_band.items()
                if band != "markers"
            },
        }

    def finish_pool(output: Path, captures: list[RenderedCapture]) -> Record:
        if detailed:
            save_blend(output / "private" / "refill-room.blend")
        return {
            "authored_layout": layout,
            "verdicts": world_verdicts(layout),
            "background_props_added": request.extra_clutter,
            "captures": {
                f"{item.capture.variant}/{item.capture.view.id}": {
                    "sha256": item.sha256,
                    **item.findings,
                }
                for item in captures
            },
        }

    return CaptureSession(prepare_capture, inspect_capture, finish_pool=finish_pool)
