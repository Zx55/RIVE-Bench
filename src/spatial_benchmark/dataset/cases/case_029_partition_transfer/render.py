"""Build the opposite-side workshops and audit the evaluated camera geometry."""

from collections.abc import Iterable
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
from spatial_benchmark.dataset.case import Point, RenderPreset
from spatial_benchmark.dataset.cases.case_029_partition_transfer.layout import (
    CAPTURES,
    COLORS,
    LAYOUT,
    PIERS,
    SIZE,
    STATES,
    answer,
    centers,
)

Obj, Material, Scene = bpy.types.Object, bpy.types.Material, bpy.types.Scene
Color = tuple[float, float, float]
WX = tuple(value / 1000 for value in LAYOUT["wall"]["x"])
WALL = LAYOUT["wall"]["y"][1] / 1000
CEILING = LAYOUT["wall"]["z"][1] / 1000
PIER = LAYOUT["piers"]["y"][1] / 1000
PIER_HALF = LAYOUT["piers"]["width"] / 2000
PIER_TOP = LAYOUT["piers"]["z"][1] / 1000
HEIGHT = LAYOUT["gauge"]["railHeight"] / 1000
PLATE_HALF = LAYOUT["receiverHalfWidth"] / 1000
SHOW_PIER = {1: PIERS[:4], 2: PIERS[1:]}
LIMIT_Y = {-1: -7.4, 1: 9.15}


def box(name: str, lo: Point, hi: Point, mat: Material, bevel: float = 0) -> Obj:
    center = tuple((a + b) / 2 for a, b in zip(lo, hi, strict=True))
    size = tuple(b - a for a, b in zip(lo, hi, strict=True))
    return cube(name, center, size, mat, bevel)


def side_box(
    name: str,
    side: int,
    x: tuple[float, float],
    y: tuple[float, float],
    z: tuple[float, float],
    mat: Material,
    bevel: float = 0,
) -> Obj:
    low, high = sorted((side * y[0], side * y[1]))
    return box(name, (x[0], low, z[0]), (x[1], high, z[1]), mat, bevel)


def axle(
    name: str,
    xyz: Point,
    radius: float,
    depth: float,
    mat: Material,
    along: str = "y",
) -> Obj:
    obj = cylinder(name, xyz, radius, depth, mat)
    if along == "y":
        obj.rotation_euler.x = pi / 2
    elif along == "x":
        obj.rotation_euler.y = pi / 2
    return obj


def surface(name: str, rgb: Color, texture: str | None) -> Material:
    mat = g.material(name, rgb, shader="diffuse")
    if texture is None:
        return mat

    tree = mat.node_tree
    diffuse = tree.nodes.get("Diffuse BSDF")
    position = tree.nodes.new("ShaderNodeNewGeometry").outputs["Position"]
    grain = tree.nodes.new("ShaderNodeTexNoise")
    grain.inputs["Scale"].default_value = 72 if texture == "concrete" else 48
    grain.inputs["Detail"].default_value = 2.0
    tree.links.new(position, grain.inputs["Vector"])

    tint = tree.nodes.new("ShaderNodeValToRGB")
    for node, gain in zip(tint.color_ramp.elements, (0.78, 1.12), strict=True):
        node.color = (*(gain * channel for channel in rgb), 1)
    tree.links.new(grain.outputs["Fac"], tint.inputs["Fac"])
    tree.links.new(tint.outputs["Color"], diffuse.inputs["Color"])

    bump = tree.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.22
    bump.inputs["Distance"].default_value = 0.0035
    tree.links.new(grain.outputs["Fac"], bump.inputs["Height"])
    tree.links.new(bump.outputs["Normal"], diffuse.inputs["Normal"])

    if texture == "masonry":
        axes = tree.nodes.new("ShaderNodeSeparateXYZ")
        planar = tree.nodes.new("ShaderNodeCombineXYZ")
        tree.links.new(position, axes.inputs[0])
        tree.links.new(axes.outputs["X"], planar.inputs["X"])
        tree.links.new(axes.outputs["Z"], planar.inputs["Y"])
        brick = tree.nodes.new("ShaderNodeTexBrick")
        brick.inputs["Scale"].default_value = 1
        brick.inputs["Brick Width"].default_value = 0.64
        brick.inputs["Row Height"].default_value = 0.29
        brick.inputs["Mortar Size"].default_value = 0.006
        brick.inputs["Mortar Smooth"].default_value = 0.007
        brick.inputs["Color1"].default_value = (*(0.96 * v for v in rgb), 1)
        brick.inputs["Color2"].default_value = (*(1.07 * v for v in rgb), 1)
        brick.inputs["Mortar"].default_value = (*(0.79 * v for v in rgb), 1)
        tree.links.new(planar.outputs[0], brick.inputs["Vector"])
        tree.links.new(brick.outputs["Color"], diffuse.inputs["Color"])
        tree.links.new(brick.outputs["Fac"], bump.inputs["Height"])
    return mat


def materials(dressed: bool) -> dict[str, Material]:
    colors = {
        "masonry": (0.58, 0.535, 0.435),
        "piers": (0.362, 0.325, 0.251),
        "collars": (0.29, 0.263, 0.204),
        "floor": (0.28, 0.266, 0.226),
        "ceiling": (0.56, 0.565, 0.541),
        "floor-joint": (0.190, 0.183, 0.162),
        "duct": (0.33, 0.355, 0.338),
        "skirt": (0.26, 0.286, 0.258),
        "rail": (0.105, 0.127, 0.126),
        "slot": (0.045, 0.051, 0.048),
        "hardware": (0.44, 0.431, 0.391),
        "dark": (0.039, 0.044, 0.042),
        "orange": (0.83, 0.171, 0.019),
        "red": (0.55, 0.044, 0.032),
        "blue": (0.036, 0.184, 0.475),
        "yellow": (0.776, 0.471, 0.046),
        "green": (0.030, 0.303, 0.138),
        "bench": (0.21, 0.244, 0.230),
        "timber": (0.41, 0.278, 0.158),
        "cloth": (0.342, 0.35, 0.31),
    }
    textures = {"masonry": "masonry", "piers": "concrete", "floor": "concrete"}
    return {
        name: surface(name, rgb, textures.get(name) if dressed else None)
        for name, rgb in colors.items()
    }


def architecture(mats: dict[str, Material], dressed: bool) -> dict[int, Obj]:
    piers = {}
    cursor = WX[0]
    for mm_x in PIERS:
        x = mm_x / 1000
        box(
            "Solid masonry partition",
            (cursor, -WALL, 0),
            (x - PIER_HALF, WALL, CEILING),
            mats["masonry"],
        )
        piers[mm_x] = box(
            f"Through pier {mm_x}",
            (x - PIER_HALF, -PIER, 0),
            (x + PIER_HALF, PIER, PIER_TOP),
            mats["piers"],
        )
        box(
            "Partition header over pier",
            (x - PIER_HALF, -WALL, PIER_TOP),
            (x + PIER_HALF, WALL, CEILING),
            mats["masonry"],
        )
        cursor = x + PIER_HALF
    box(
        "Solid masonry partition",
        (cursor, -WALL, 0),
        (WX[1], WALL, CEILING),
        mats["masonry"],
    )

    low_y, high_y = LIMIT_Y.values()
    box(
        "Sealed concrete floor",
        (WX[0], low_y, -0.17),
        (WX[1], high_y, 0),
        mats["floor"],
    )
    box(
        "Workshop ceiling",
        (WX[0], low_y, CEILING),
        (WX[1], high_y, CEILING + 0.16),
        mats["ceiling"],
    )
    for x in WX:
        box(
            "Workshop side wall",
            (x - 0.12, low_y, 0),
            (x + 0.12, high_y, CEILING),
            mats["masonry"],
        )
    for side in (-1, 1):
        side_box(
            "Workshop rear wall",
            side,
            WX,
            (abs(LIMIT_Y[side]), abs(LIMIT_Y[side]) + 0.15),
            (0, CEILING),
            mats["masonry"],
        )
        finish_face(mats, dressed, side)
    return piers


def finish_face(mats: dict[str, Material], dressed: bool, side: int) -> None:
    pairs = zip(PIERS, PIERS[1:])
    spans = [(WX[0], PIERS[0] / 1000 - PIER_HALF)]
    spans.extend((a / 1000 + PIER_HALF, b / 1000 - PIER_HALF) for a, b in pairs)
    spans.append((PIERS[-1] / 1000 + PIER_HALF, WX[1]))
    for i, (a, b) in enumerate(spans):
        side_box(
            "Protective wall skirt",
            side,
            (a, b),
            (WALL, 0.224),
            (0, 0.145),
            mats["skirt"],
            0.002,
        )
        if 0 < i < len(spans) - 1:
            span = (a + 0.008, b - 0.008)
            side_box(
                "Unistrut mounting rail",
                side,
                span,
                (0.212, 0.247),
                (1.291, 1.449),
                mats["rail"],
                0.004,
            )
            side_box(
                "Recessed rail slot",
                side,
                span,
                (0.247, 0.250),
                (1.350, 1.390),
                mats["slot"],
                0.001,
            )
            if dressed:
                count = int((span[1] - span[0]) / 0.47)
                midpoint = sum(span) / 2
                for j in range(count + 1):
                    x = midpoint + (j - count / 2) * 0.47
                    for z in (1.316, 1.423):
                        axle(
                            "Flush rail screw",
                            (x, 0.250 * side, z),
                            0.010,
                            0.005,
                            mats["hardware"],
                        )

    for mm_x in PIERS:
        x = mm_x / 1000
        x_edges = (x - PIER_HALF - 0.006, x + PIER_HALF + 0.006)
        for z in ((0.124, 0.151), (2.733, 2.773)):
            side_box(
                "Pieced pier collar",
                side,
                x_edges,
                (PIER, PIER + 0.022),
                z,
                mats["collars"],
                0.002,
            )
    if not dressed:
        return

    for x in range(-1, 11):
        side_box(
            "Slab control joint",
            side,
            (x, x + 0.007),
            (0.365, abs(LIMIT_Y[side]) - 0.040),
            (0.0, 0.001),
            mats["floor-joint"],
        )
    for y in range(1, 9):
        if y < abs(LIMIT_Y[side]):
            side_box(
                "Slab cross joint",
                side,
                WX,
                (y, y + 0.009),
                (0.001, 0.002),
                mats["floor-joint"],
            )

    for x in (0.96, 3.95, 6.55, 8.95):
        side_box(
            "Small ceiling conduit clip",
            side,
            (x - 0.027, x + 0.027),
            (0.319, 0.390),
            (2.929, 2.992),
            mats["hardware"],
            0.006,
        )
    for z in (2.959, 3.016):
        axle(
            "Galvanized conduit above collars",
            (sum(WX) / 2, 0.379 * side, z),
            0.016,
            WX[1] - WX[0],
            mats["duct"],
            "x",
        )
    for a, b in ((-0.6, 1.6), (2.23, 4.48), (5.16, 7.43), (8.06, 10.28)):
        side_box(
            "Linear workshop light housing",
            side,
            (a, b),
            (0.65, 0.80),
            (3.161, 3.234),
            mats["duct"],
            0.014,
        )
        light = bpy.data.materials.get("Frosted light diffuser")
        if light is None:
            light = g.material("Frosted light diffuser", (0.91, 0.88, 0.80))
        side_box(
            "Frosted luminaire diffuser",
            side,
            (a + 0.027, b - 0.027),
            (0.667, 0.783),
            (3.153, 3.165),
            light,
            0.009,
        )
    for x in (0.47, 3.34, 6.47, 9.63):
        side_box(
            "Low enclosed outlet",
            side,
            (x - 0.044, x + 0.044),
            (0.212, 0.238),
            (0.34, 0.40),
            mats["duct"],
            0.008,
        )


def clutter(mats: dict[str, Material]) -> list[Obj]:
    props = [
        side_box(
            "Unused secondary workbench",
            1,
            (7.11, 8.54),
            (0.50, 1.10),
            (0.766, 0.828),
            mats["timber"],
            0.015,
        ),
        side_box(
            "Unused bench lower shelf",
            1,
            (7.14, 8.51),
            (0.51, 1.09),
            (0.163, 0.200),
            mats["bench"],
            0.008,
        ),
        side_box(
            "Folded neutral drop cloth",
            1,
            (7.37, 7.79),
            (0.746, 1.027),
            (0.828, 0.851),
            mats["cloth"],
            0.011,
        ),
        side_box(
            "Closed case on shelf",
            1,
            (7.84, 8.20),
            (0.60, 0.88),
            (0.200, 0.343),
            mats["bench"],
            0.020,
        ),
        side_box(
            "Low empty parts bin",
            -1,
            (0.46, 0.88),
            (0.55, 0.89),
            (0.02, 0.34),
            mats["bench"],
            0.025,
        ),
    ]
    for x in (7.19, 8.46):
        for y in (0.569, 1.027):
            props.append(
                side_box(
                    "Unused workbench leg",
                    1,
                    (x - 0.032, x + 0.032),
                    (y - 0.032, y + 0.032),
                    (0.012, 0.766),
                    mats["bench"],
                    0.005,
                )
            )
    return props


def hardware(mats: dict[str, Material]) -> dict[str, list[Obj]]:
    gauge = [
        box(
            "Survey pointer clip",
            (-0.049, -0.285, 1.444),
            (0.049, -0.244, 1.502),
            mats["hardware"],
            0.004,
        ),
        axle("Orange survey marker", (0, -0.279, HEIGHT), 0.112, 0.050, mats["orange"]),
        axle(
            "Orange marker witness center",
            (0, -0.306, HEIGHT),
            0.031,
            0.004,
            mats["hardware"],
        ),
        axle(
            "Orange marker dark center", (0, -0.309, HEIGHT), 0.012, 0.003, mats["dark"]
        ),
    ]
    assemblies = {"gauge": gauge}
    for color in COLORS:
        plates = [
            box(
                f"{color} mounting plate",
                (-PLATE_HALF, 0.248, 1.254),
                (PLATE_HALF, 0.292, 1.486),
                mats[color],
                0.012,
            ),
            axle(
                f"{color} plate center recess",
                (0, 0.294, HEIGHT),
                0.034,
                0.007,
                mats["dark"],
            ),
            axle(
                f"{color} plate center seat",
                (0, 0.298, HEIGHT),
                0.016,
                0.004,
                mats["hardware"],
            ),
        ]
        for x in (-0.096, 0.096):
            plates.append(
                axle(
                    f"{color} plate fastener",
                    (x, 0.294, HEIGHT),
                    0.017,
                    0.007,
                    mats["hardware"],
                )
            )
            plates.append(
                axle(
                    f"{color} plate bolt socket",
                    (x, 0.298, HEIGHT),
                    0.007,
                    0.004,
                    mats["dark"],
                )
            )
        assemblies[color] = plates
    for name, assembly in assemblies.items():
        for obj in assembly:
            obj["hardware"] = name
    return assemblies


def project(scene: Scene, camera: Obj, point: Point) -> tuple[float, float]:
    u, v, _ = world_to_camera_view(scene, camera, Vector(point))
    return (round(u * SIZE[0], 4), round((1 - v) * SIZE[1], 4))


def owner(scene: Scene, camera: Obj, point: Point) -> str:
    direction = (Vector(point) - camera.location).normalized()
    deps = bpy.context.evaluated_depsgraph_get()
    hit, _, _, _, obj, _ = scene.ray_cast(deps, camera.location, direction)
    return str(obj.get("hardware", obj.name)) if hit else ""


def bounds(objects: Iterable[Obj]) -> list[Point]:
    return [
        tuple(obj.matrix_world @ Vector(p)) for obj in objects for p in obj.bound_box
    ]


def crossed_margin(eye: Point, point: Point, face: int) -> float:
    x, y, z = eye
    t = (WALL * face - y) / (point[1] - y)
    cut_x = x + t * (point[0] - x)
    cut_z = z + t * (point[2] - z)
    if not 0 < t < 1:
        raise ValueError("Concealed geometry must be beyond the opaque wall face.")
    return min(cut_x - WX[0], WX[1] - cut_x, cut_z, CEILING - cut_z)


def inspect_view(
    scene: Scene,
    camera: Obj,
    capture: Capture,
    piers: dict[int, Obj],
    assemblies: dict[str, list[Obj]],
) -> Record:
    _, state, view = CAPTURES[capture.view.id]
    face = -1 if view == 1 else 1
    expected = centers(capture.variant, state)
    mm_readings = {
        key: round(1000 * pieces[0].matrix_world.translation.x)
        for key, pieces in assemblies.items()
    }
    if mm_readings != expected:
        raise ValueError(
            f"Evaluated assembly centers differ from the layout: {mm_readings}."
        )

    front = {
        key: pieces
        for key, pieces in assemblies.items()
        if (key == "gauge") == (view == 1)
    }
    hidden = {key: pieces for key, pieces in assemblies.items() if key not in front}
    wall_margin = min(
        crossed_margin(tuple(camera.location), point, face)
        for point in bounds(obj for pieces in hidden.values() for obj in pieces)
    )
    if wall_margin < 0.75:
        raise ValueError("An opposite-face hardware bound approaches the wall edge.")

    visible_piers = {}
    for mm in SHOW_PIER[view]:
        x = mm / 1000
        for dx in (-PIER_HALF + 0.008, 0, PIER_HALF - 0.008):
            for z in (0.236, 0.755, HEIGHT, 2.239, 2.860):
                ray_point = (x + dx, face * PIER, z)
                if owner(scene, camera, ray_point) != piers[mm].name:
                    raise ValueError(
                        f"An architectural silhouette is obstructed: {view}, {ray_point}."
                    )
        edges = sorted(
            project(scene, camera, (x + dx, face * PIER, HEIGHT))[0]
            for dx in (-PIER_HALF, PIER_HALF)
        )
        visible_piers[str(mm)] = edges

    excluded_pier = PIERS[-1] if view == 1 else PIERS[0]
    out_of_frame = min(
        project(scene, camera, p)[0] - SIZE[0] for p in bounds([piers[excluded_pier]])
    )
    screen_ends = WX if view == 1 else tuple(reversed(WX))
    wall_edges = [
        [
            project(scene, camera, (x, y, z))[0]
            for z in (0, CEILING)
            for y in (-WALL, WALL)
        ]
        for x in screen_ends
    ]
    ends_out = min(-max(wall_edges[0]), min(wall_edges[1]) - SIZE[0])
    if out_of_frame < 10 or ends_out < 20:
        raise ValueError(
            f"Partition end or unshared pier enters view {view}: {ends_out}, {out_of_frame}."
        )

    cue_centers = {}
    plane_shift = {}
    for key in front:
        x = expected[key] / 1000
        point = (x, -0.311 if key == "gauge" else 0.300, HEIGHT)
        if owner(scene, camera, point) != key:
            raise ValueError(f"The {key} mating center has no visible RGB witness.")
        cue_centers[key] = project(scene, camera, point)
        projection = project(scene, camera, (x, face * PIER, HEIGHT))
        plane_shift[key] = round(abs(cue_centers[key][0] - projection[0]), 3)
    if max(plane_shift.values()) > 4:
        raise ValueError("The hardware is too far from the pier-face read plane.")

    return {
        "state": state,
        "original_view": view,
        "raster_size": list(SIZE),
        "visible_pier_edge_px": visible_piers,
        "cue_center_px": cue_centers,
        "max_cue_to_pier_plane_shift_px": max(plane_shift.values()),
        "hidden_assembly_wall_guard_mm": round(1000 * wall_margin),
        "excluded_pier_frustum_px": round(out_of_frame),
        "wall_end_frustum_px": round(ends_out),
        "assembly_centers_mm": mm_readings,
    }


def partition_transfer(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    scene = g.scene()
    g.configure_render(
        scene, preset.width, preset.height, preset.threads, preset.samples
    )
    scene.cycles.max_bounces = 3
    scene.cycles.transparent_max_bounces = 0
    scene.render.image_settings.color_mode = "RGB"
    dressed = request.stage != "prototype"
    if dressed:
        scene.view_settings.exposure = -0.42
        scene.view_settings.look = "AgX - Medium High Contrast"
    mats = materials(dressed)
    piers = architecture(mats, dressed)
    props = clutter(mats) if request.extra_clutter else []
    assemblies = hardware(mats)
    origins = {
        obj.name: obj.location.x for pieces in assemblies.values() for obj in pieces
    }
    for side in (-1, 1):
        for i, x in enumerate((0.85, 4.25, 7.87, 9.65)):
            lamp = area((x, 1.87 * side, 3.023), 2.75, 410 if i < 3 else 230)
            lamp.rotation_euler.x = -0.57 * side
        broad = area((4.55, 4.80 * side, 3.005), 4.10, 740)
        broad.rotation_euler.x = -0.74 * side

    def prepare(capture: Capture) -> Scene:
        _, state, _ = CAPTURES[capture.view.id]
        for name, x in centers(capture.variant, state).items():
            for obj in assemblies[name]:
                obj.location.x = origins[obj.name] + x / 1000
        return scene

    def inspect(active: Scene, camera: Obj, capture: Capture) -> Record:
        return inspect_view(active, camera, capture, piers, assemblies)

    def finish(output: Path, captures: list[RenderedCapture]) -> Record:
        return {
            "authored_layout": layout,
            "stage": request.stage,
            "background_props": [obj.name for obj in props],
            "answers": {
                variant: {state: answer(variant, state) for state in states}
                for variant, states in STATES.items()
            },
            "captures_inspected": [
                {
                    "variant": item.capture.variant,
                    "view": item.capture.view.id,
                    "sha256": item.sha256,
                    "camera": item.camera,
                    "findings": item.findings,
                }
                for item in captures
            ],
        }

    return CaptureSession(prepare, inspect, finish_pool=finish)
