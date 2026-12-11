"""Build role-specific survey photographs and verify projected mesh witnesses."""

from math import radians
from pathlib import Path

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

from spatial_benchmark.blender import geometry as blender
from spatial_benchmark.blender.objects import area
from spatial_benchmark.dataset.authoring.spec import (
    Capture,
    CaptureSession,
    Record,
    RenderedCapture,
    RenderRequest,
)
from spatial_benchmark.dataset.case import RenderPreset
from spatial_benchmark.dataset.cases.case_002_service_linkage import fixtures as f
from spatial_benchmark.dataset.cases.case_002_service_linkage.layout import (
    FILM,
    OPTIONS,
    world_name,
)

Scene = bpy.types.Scene
Object = bpy.types.Object


def mesh_range(obj: Object, axis: int) -> tuple[float, float]:
    coords = [(obj.matrix_world @ Vector(v))[axis] * 1000 for v in obj.bound_box]
    return min(coords), max(coords)


def guide_audit(scene: Scene, record: Record, installed: bool) -> Record:
    world = record["world"]
    moving = scene.objects["Moving rectangular witness shoe"]
    fixed = scene.objects["Stationary bore bracket"]
    start_center = fixed.location.copy()
    origin = record["selected_elbow_mm"] if installed else (0, 0)
    detents = sorted(
        obj.location.x * 1000
        for obj in scene.objects
        if obj.name.startswith("Keeper detent")
    )
    bottom = min((moving.matrix_world @ Vector(v)).z for v in moving.bound_box) * 1000
    assert abs(bottom - 795) < 0.01
    for center, expected in zip(detents, (-80, world["far_detent"]), strict=True):
        assert abs(center - origin[0] - expected) < 0.01

    # Operate the separate slider through both rail stops, preserving the bracket.
    slider = [
        scene.objects[name]
        for name in (
            "Shoe sliding carriage",
            "Shoe downtab",
            "Moving rectangular witness shoe",
        )
    ]
    rail_parts = sorted(
        (o for o in scene.objects if o.name.startswith("Stationary keyed guide rails")),
        key=lambda obj: obj.location.y,
    )
    assert len(rail_parts) == 2
    carrier_y = mesh_range(slider[0], 1)
    lateral_gap = min(
        carrier_y[0] - mesh_range(rail_parts[0], 1)[1],
        mesh_range(rail_parts[1], 1)[0] - carrier_y[1],
    )
    z_gap = mesh_range(fixed, 2)[0] - mesh_range(moving, 2)[1]
    travel_min = origin[0] - 80 - 8
    travel_max = origin[0] + world["far_detent"] + 8
    for part in rail_parts:
        x0, x1 = mesh_range(part, 0)
        assert x0 < travel_min < travel_max < x1
    assert lateral_gap > 0.99 and z_gap >= 31
    coords = [obj.location.x for obj in slider]
    for offset in (-80, world["far_detent"]):
        for obj in slider:
            obj.location.x += (offset + 67) / 1000
        assert (fixed.location - start_center).length == 0
        assert abs(moving.location.x * 1000 - origin[0] - offset) < 0.01
        for obj, x in zip(slider, coords, strict=True):
            obj.location.x = x
    if installed:
        shaft = scene.objects["Installed center shaft"]
        assert abs(shaft.location.x * 1000 - origin[0]) < 0.01
        assert abs(shaft.location.y * 1000 - origin[1]) < 0.01
    bpy.context.view_layer.update()
    return {
        "installed": installed,
        "shoe_contact_level_mm": round(bottom, 3),
        "stationary_bore_independent_motion": True,
        "detents_mm_relative_to_bore": [round(v - origin[0], 3) for v in detents],
        "continuous_guide_wall_least_gap_mm": 1,
        "vertical_clearance_to_mount_mm": 31,
    }


def workroom(role: int, palette: f.Palette, clutter: bool) -> None:
    cx, cy = FILM[role][:2]
    f.solid("Workshop flooring", (-430, -680, -25), (2100, 760, 0), palette["floor"], 5)
    f.solid(
        "Edge of machinist cabinet",
        (cx - 617, cy - 506, 26),
        (cx + 617, cy - 465, 659),
        palette["spruce"],
        6,
    )
    f.solid(
        "Machinist bench top",
        (cx - 652, cy - 447, 634),
        (cx + 652, cy + 488, 661),
        palette["deck"],
        10,
    )
    for x in (-487, 486):
        f.solid(
            "Blackened bench leg",
            (cx + x - 29, cy - 381, 3),
            (cx + x + 29, cy - 315, 658),
            palette["rail"],
            8,
        )
    if not clutter:
        return
    for k, length in enumerate((66, 82, 96)):
        x = cx - 184 + 62 * k
        y = cy - 315
        f.solid(
            "Hex key handle", (x, y, 664), (x + 9, y + length, 675), palette["black"], 1
        )
        f.solid(
            "Hex key bent end",
            (x, y + length - 8, 664),
            (x + 25, y + length, 675),
            palette["black"],
            1,
        )
    for x, y in ((cx + 380, cy + 326), (cx + 415, cy + 346)):
        f.disc("Spare machined spacer", (x, y, 673), 14, 20, palette["steel"])
    if role in {1, 2, 4, 5, 7}:
        f.solid(
            "Folded wiping rag",
            (cx + 133, cy + 237, 661),
            (cx + 350, cy + 312, 675),
            palette["linen"],
            8,
        )
        for x in (cx + 145, cx + 163, cx + 184):
            f.solid(
                "Woven seam",
                (x, cy + 243, 675),
                (x + 3, cy + 304, 675.8),
                palette["mat"],
                0.4,
            )


def calibrated_scene(
    record: Record, request: RenderRequest, preset: RenderPreset, role: int
) -> tuple[Scene, dict[str, f.Vec]]:
    scene = blender.scene()
    blender.configure_render(
        scene,
        preset.width,
        preset.height,
        preset.threads,
        request.samples or preset.samples,
    )
    scene.render.image_settings.color_mode = "RGB"
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.exposure = -2.25
    scene.cycles.seed = 26
    scene.cycles.max_bounces = 2
    scene.cycles.diffuse_bounces = 1
    scene.world.use_nodes = True
    bg = scene.world.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (0.85, 0.89, 0.98, 1)
    bg.inputs["Strength"].default_value = 0.5
    x, y = FILM[role][:2]
    area(((x - 250) / 1000, (y - 391) / 1000, 2.25), 1.7, 103)
    area(((x + 616) / 1000, (y + 532) / 1000, 2.60), 1.8, 77)

    materials = f.palette(request.stage == "prototype")
    workroom(role, materials, request.extra_clutter)
    world = record["world"]
    if role < 3:
        marks = f.isolated_link(world, role, materials)
    elif role == 3:
        marks = f.upper_fixture(record, materials)
    elif role == 4:
        marks = f.selector(world, materials)
    elif role == 5:
        marks = f.guide(world, materials)
    else:
        marks = f.tray(world, materials, role == 6)
    return scene, marks


def first_part(scene: Scene, point: f.Vec) -> str:
    start = f.mm((point[0], point[1], 2500))
    hit = scene.ray_cast(bpy.context.evaluated_depsgraph_get(), start, (0, 0, -1))
    return hit[4].name if hit[0] else "nothing"


def visible_points(
    scene: Scene, camera: Object, marks: dict[str, f.Vec]
) -> tuple[dict[str, list[float]], dict[str, str]]:
    projected = {}
    first_hits = {}
    for name, point in marks.items():
        u, v, depth = world_to_camera_view(scene, camera, Vector(f.mm(point)))
        if not 0.02 < u < 0.98 or not 0.02 < v < 0.98 or depth <= 0:
            raise ValueError(f"Clipped witness {name}: {(u, v, depth)}.")
        first_hit = first_part(scene, point)
        if first_hit != name:
            raise ValueError(f"{name} is hidden behind {first_hit}.")
        projected[name] = [
            round(u * scene.render.resolution_x, 5),
            round((1 - v) * scene.render.resolution_y, 5),
        ]
        first_hits[name] = first_hit
    return projected, first_hits


def linkage(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    marks: dict[str, f.Vec] = {}

    def prepare(capture: Capture) -> Scene:
        nonlocal marks
        world = world_name(capture.variant, capture.view.id)
        scene, marks = calibrated_scene(
            layout["worlds"][world], request, preset, capture.view.id % 10
        )
        return scene

    def inspect(scene: Scene, camera: Object, capture: Capture) -> Record:
        role = capture.view.id % 10
        _, _, _, width, roll = FILM[role]
        camera.data.type = "ORTHO"
        camera.data.ortho_scale = width / 1000
        camera.rotation_euler = (0, 0, radians(roll))
        bpy.context.view_layer.update()
        px, first_hits = visible_points(scene, camera, marks)
        key = world_name(capture.variant, capture.view.id)
        record = layout["worlds"][key]
        world = record["world"]
        hidden = {}
        if role == 3:
            ex, ey = record["selected_elbow_mm"]
            hidden["chosen_joint"] = first_part(scene, (ex, ey, 1125))
            hidden["other_branch"] = first_part(scene, (ex, -ey, 1125))
            assert all(
                s.split(".")[0]
                in {
                    "Opaque upper linkage cover",
                    "Opaque upper side return",
                    "Machinist rule",
                }
                for s in hidden.values()
            ), hidden
        if role == 6:
            for option, (x, y) in zip(OPTIONS, world["pucks"], strict=True):
                hidden[option] = first_part(scene, (x + world["dock_offset"], y, 795))
            assert all(s == "Opaque removable tray lid" for s in hidden.values()), (
                hidden
            )
        return {
            "world": key,
            "role": role,
            "projected_witness_px": px,
            "mesh_first_hits": first_hits,
            "occluded_witnesses": hidden,
            "orthographic_width_m": round(camera.data.ortho_scale, 7),
            "projection": camera.data.type,
            "mechanics": guide_audit(scene, record, role == 3)
            if role in (3, 5)
            else {},
        }

    def finish(_root: Path, rendered: list[RenderedCapture]) -> Record:
        return {
            "authored_layout": layout,
            "stage": request.stage,
            "extra_clutter": request.extra_clutter,
            "captures_inspected": [
                {
                    "variant": row.capture.variant,
                    "view": row.capture.view.id,
                    "path": row.capture.relative_path.as_posix(),
                    "sha256": row.sha256,
                    "camera": row.camera,
                    "findings": row.findings,
                }
                for row in rendered
            ],
        }

    return CaptureSession(prepare, inspect, finish_pool=finish)
