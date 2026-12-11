"""Build and inspect the floor evidence and hidden ceiling mechanism."""

from math import atan2, cos, radians, sqrt
from pathlib import Path
from random import Random

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Matrix, Vector

from spatial_benchmark.blender import geometry as g
from spatial_benchmark.blender.objects import area, cube, cylinder
from spatial_benchmark.dataset.authoring.spec import (
    Capture,
    CaptureSession,
    Record,
    RenderedCapture,
    RenderRequest,
)
from spatial_benchmark.dataset.case import RenderPreset, View
from spatial_benchmark.dataset.cases.case_009_hoist_transfer.layout import (
    FEATURES,
    UNIT_M,
    VIEWS,
    VISIBLE,
    relative,
    squared,
    verdict,
)

Scene = bpy.types.Scene
Object = bpy.types.Object
Material = bpy.types.Material


def distance(target: Object, coords: list[int]) -> bool:
    x, y = (round(val / UNIT_M) for val in target.location[:2])
    return [x, y] == coords


def isolate_lighting(obj: Object) -> None:
    """Keep the directional evidence defined by the paint and projected dot."""
    obj.visible_shadow = False
    obj.visible_diffuse = False
    obj.visible_glossy = False
    obj.visible_transmission = False
    obj.visible_volume_scatter = False


def label(
    scene: Scene,
    name: str,
    text: str,
    point: tuple[float, float, float],
    size: float,
    material: Material,
    rotation: float = 0,
) -> Object:
    curve = bpy.data.curves.new(name, "FONT")
    curve.body, curve.align_x, curve.align_y = text, "CENTER", "CENTER"
    curve.size = size
    obj = bpy.data.objects.new(name, curve)
    scene.collection.objects.link(obj)
    obj.location = point
    obj.rotation_euler.z = rotation
    curve.materials.append(material)
    return obj


def sheet(
    scene: Scene,
    name: str,
    verts: list[tuple[float, float, float]],
    faces: list[tuple[int, ...]],
    materials: list[Material],
) -> Object:
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    scene.collection.objects.link(obj)
    for material in materials:
        mesh.materials.append(material)
    return obj


def quarry_material(name: str, shade: float, dressed: bool) -> Material:
    tone = (shade * 1.05, shade, shade * 0.91)
    material = g.material(name, tone, shader="diffuse")
    if dressed:
        nodes, links = material.node_tree.nodes, material.node_tree.links
        diffuse = nodes.get("Diffuse BSDF")
        noise = nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = 24
        noise.inputs["Detail"].default_value = 3
        coords = nodes.new("ShaderNodeTexCoord")
        links.new(coords.outputs["Object"], noise.inputs["Vector"])
        ramp = nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].color = (*(c * 0.57 for c in tone), 1)
        ramp.color_ramp.elements[1].color = (*(c * 1.16 for c in tone), 1)
        links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
        links.new(ramp.outputs["Color"], diffuse.inputs["Color"])
        bump = nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = 0.16
        bump.inputs["Distance"].default_value = 0.005
        links.new(noise.outputs["Fac"], bump.inputs["Height"])
        links.new(bump.outputs["Normal"], diffuse.inputs["Normal"])
    return material


def structure(
    scene: Scene, layout: Record, palette: dict[str, Material], dressed: bool
) -> None:
    x0, y0, x1, y1 = layout["room_extent_in_tiles"]
    verts, faces = [], []
    for x in range(x0, x1):
        for y in range(y0, y1):
            start = len(verts)
            verts.extend(
                ((x + dx) / 2, (y + dy) / 2, 0)
                for dx, dy in (
                    (0.009, 0.009),
                    (0.991, 0.009),
                    (0.991, 0.991),
                    (0.009, 0.991),
                )
            )
            faces.append(tuple(range(start, start + 4)))
    mats = [
        quarry_material(f"Quarry tile {i}", tone, dressed)
        for i, tone in enumerate((0.29, 0.323, 0.38, 0.40, 0.44, 0.47))
    ]
    tiles = sheet(scene, "500 mm square quarry tile", verts, faces, mats)
    rng = Random(1321)
    for face in tiles.data.polygons:
        face.material_index = rng.randrange(len(mats)) if dressed else 3

    cube(
        "Continuous grey grout bed",
        (0, 0, -0.055),
        (9.3, 8.3, 0.098),
        palette["grout"],
        0,
    )
    for x in (-4.6, 4.6):
        cube("Block side wall", (x, 0, 2.75), (0.17, 8.4, 5.5), palette["wall"], 0)
    for y in (-4.1, 4.1):
        cube("Block end wall", (0, y, 2.75), (9.4, 0.17, 5.5), palette["wall"], 0)
    cover = cube(
        "Opaque roof drive windage cover",
        (0, 0, 5.65),
        (8.7, 7.8, 0.16),
        palette["metal"],
    )
    isolate_lighting(cover)
    cube(
        "West fixed toe guard",
        (-3.14, 0, 0.032),
        (0.11, 5.65, 0.063),
        palette["metal"],
        0.007,
    )
    cube(
        "West yellow toe guard cap",
        (-3.10, 0, 0.066),
        (0.032, 5.65, 0.008),
        palette["yellow"],
        0.003,
    )
    for y in range(-5, 6):
        cylinder(
            "Toe guard fastener",
            (-3.145, y * 0.5, 0.067),
            0.014,
            0.009,
            palette["bolt"],
        )
        tick = cube(
            "Toe guard caution stripe",
            (-3.105, y * 0.5, 0.072),
            (0.069, 0.029, 0.002),
            palette["ink"],
            0,
        )
        tick.rotation_euler.z = 0.47
    cube(
        "South painted load bay line",
        (0.90, -2.36, 0.001),
        (1.55, 0.047, 0.002),
        palette["yellow"],
        0,
    )
    cube(
        "East painted load bay line",
        (3.47, 0.53, 0.001),
        (0.050, 1.45, 0.002),
        palette["yellow"],
        0,
    )
    label(
        scene,
        "Floor safety stencil",
        "HOIST TEST BAY",
        (-0.62, 1.08, 0.0015),
        0.15,
        palette["ink"],
    )
    label(
        scene,
        "Floor safety subline",
        "KEEP CLEAR DURING LIFT",
        (-0.61, 0.965, 0.0015),
        0.067,
        palette["ink"],
    )


def register(layout: Record, palette: dict[str, Material]) -> dict[str, list[Object]]:
    strips = {
        "green": ((-1.125, 0, 0.0025), (0.034, 5.70, 0.005)),
        "amber": ((0.855, -1.815, 0.0025), (1.32, 0.033, 0.005)),
        "violet": ((1.375, 0.54, 0.0025), (0.031, 1.48, 0.005)),
    }
    for name, (center, dims) in strips.items():
        cube(f"{name} expansion joint cover", center, dims, palette[name], 0.002)
    result = {}
    for name, point in layout["ties"].items():
        color, suffix = name.split("_")
        count = int(suffix)
        x, y = (coord * UNIT_M for coord in point)
        plate = cube(
            f"Register {name}",
            (x, y, 0.009),
            (0.20, 0.110, 0.017),
            palette[color],
            0.012,
        )
        bolts = [
            cylinder(
                f"{name} galvanized retention stud {i}",
                (x + (i - (count - 1) / 2) * 0.048, y, 0.021),
                0.011,
                0.008,
                palette["bolt"],
            )
            for i in range(count)
        ]
        result[name] = [plate, *bolts]
    return result


def build_marks(scene: Scene, palette: dict[str, Material]) -> dict[str, list[Object]]:
    objects: dict[str, list[Object]] = {}
    for name in FEATURES:
        if name in ("P1", "P2", "P3"):
            objects[name] = [
                cylinder(
                    f"Recorded laser halo {name}",
                    (0, 0, 0.0019),
                    0.027,
                    0.0005,
                    palette["halo"],
                ),
                cylinder(
                    f"Recorded laser center {name}",
                    (0, 0, 0.0023),
                    0.011,
                    0.0004,
                    palette["laser"],
                ),
            ]
        elif name in ("START", "STOP"):
            color = "yellow" if name == "START" else "amber"
            objects[name] = [
                cylinder(
                    f"{name} floor alignment disc",
                    (0, 0, 0.003),
                    0.060,
                    0.006,
                    palette[color],
                ),
                cylinder(
                    f"{name} disc center", (0, 0, 0.0065), 0.008, 0.001, palette["ink"]
                ),
                label(
                    scene,
                    f"{name} floor stencil",
                    name,
                    (0.224 if name == "START" else -0.224, 0, 0.0017),
                    0.068,
                    palette["ink"],
                ),
            ]
        else:
            turn = 3.14159 if name in ("A", "B") else -1.570796
            text_x, text_y = (0, 0.063) if name in ("A", "B") else (-0.063, 0)
            support = cube(
                f"Removable receiving pad {name}",
                (0, 0, 0.012),
                (0.244, 0.208, 0.024),
                palette["pad"],
                0.009,
            )
            cross = [
                cube(
                    f"{name} black centering mark {axis}",
                    (0, 0, 0.0244 + axis * 0.00012),
                    dims,
                    palette["ink"],
                    0,
                )
                for axis, dims in enumerate(
                    ((0.086, 0.007, 0.0007), (0.007, 0.086, 0.0007))
                )
            ]
            stamp = label(
                scene,
                f"Stamp {name}",
                name,
                (text_x, text_y, 0.025),
                0.081,
                palette["ink"],
                turn,
            )
            objects[name] = [support, *cross, stamp]
        for obj in objects[name]:
            isolate_lighting(obj)
    return objects


def open_parts_bin(
    name: str, x: float, y: float, palette: dict[str, Material]
) -> list[Object]:
    dimensions = (0.32, 0.22)
    dx, dy = dimensions
    resin, fittings = palette["case"], palette["bolt"]
    objects = [
        cube(f"{name} bottom", (x, y, 0.014), (*dimensions, 0.025), resin, 0.012)
    ]
    for sign in (-1, 1):
        objects.append(
            cube(
                f"{name} long wall",
                (x, y + sign * dy / 2, 0.066),
                (dx + 0.018, 0.021, 0.122),
                resin,
                0.008,
            )
        )
        objects.append(
            cube(
                f"{name} short wall",
                (x + sign * dx / 2, y, 0.066),
                (0.021, dy - 0.017, 0.122),
                resin,
                0.008,
            )
        )
        objects.append(
            cube(
                f"{name} hand grip",
                (x, y + sign * dy / 2, 0.13),
                (0.102, 0.027, 0.018),
                palette["rubber"],
                0.007,
            )
        )
    bar = cube(
        f"{name} spare fastener shaft",
        (x + 0.019, y + 0.024, 0.037),
        (0.157, 0.022, 0.021),
        fittings,
        0.004,
    )
    bar.rotation_euler.z = 0.45
    objects.append(bar)
    objects.append(
        cylinder(
            f"{name} loose coupling",
            (x - 0.092, y - 0.031, 0.042),
            0.025,
            0.025,
            fittings,
        )
    )
    return objects


def add_dressed_props(palette: dict[str, Material]) -> list[Object]:
    objects = []
    # The clutter belongs to the low storage margins around the main work cell.
    for i, y in enumerate((-2.40, 1.65)):
        objects.append(
            cube(
                f"West hand-tool case {i}",
                (-3.23, y, 0.117),
                (0.30, 0.40, 0.205),
                palette["case"],
                0.027,
            )
        )
        objects.append(
            cube(
                f"West tool case handle {i}",
                (-3.069, y, 0.134),
                (0.021, 0.097, 0.029),
                palette["bolt"],
                0.005,
            )
        )
    objects.extend(open_parts_bin("East parts bin", 2.64, 1.235, palette))
    objects.extend(open_parts_bin("South parts bin", 1.59, -1.045, palette))
    x, y = -0.984, 1.36
    objects.append(
        cube(
            "North service cart body",
            (x, y, 0.29),
            (0.42, 0.27, 0.44),
            palette["cabinet"],
            0.013,
        )
    )
    objects.append(
        cube(
            "North service cart tray",
            (x, y, 0.525),
            (0.46, 0.30, 0.026),
            palette["metal"],
            0.008,
        )
    )
    for z in (0.19, 0.30, 0.41):
        objects.append(
            cube(
                "North service cart drawer face",
                (x, y - 0.143, z),
                (0.392, 0.018, 0.090),
                palette["cabinet"],
                0.006,
            )
        )
        objects.append(
            cube(
                "North service cart drawer pull",
                (x, y - 0.158, z + 0.019),
                (0.26, 0.025, 0.012),
                palette["bolt"],
                0.005,
            )
        )
    for side in (-1, 1):
        wheel = cylinder(
            "North service cart wheel",
            (x + side * 0.16, y - 0.084, 0.045),
            0.045,
            0.030,
            palette["rubber"],
        )
        wheel.rotation_euler.y = 1.570796
        objects.append(wheel)
    return objects


def make_camera(scene: Scene, view: View, preset: RenderPreset) -> Object:
    bounds, (up_x, up_y), deg, _ = VIEWS[view.id]
    x0, y0, x1, y1 = bounds
    camera = scene.objects.get(view.name)
    if camera is None:
        camera = g.perspective(view.eye, view.look_at, view.lens_mm)
        camera.name = view.name
        forward = (Vector(view.look_at) - Vector(view.eye)).normalized()
        right = Vector((up_y, -up_x, 0))
        up = right.cross(forward)
        camera.rotation_euler = Matrix((right, up, -forward)).transposed().to_euler()
        camera.data.sensor_fit = "HORIZONTAL"
    if up_x:
        width, height = y1 - y0, x1 - x0
    else:
        width, height = x1 - x0, y1 - y0
    # Keep a stable sampling density while allowing portrait service photos.
    scene.render.resolution_x = round(preset.width * min(1, width / 6750))
    scene.render.resolution_y = round(
        scene.render.resolution_x * height / width * cos(radians(deg))
    )
    return camera


def moving_hoist(
    palette: dict[str, Material], z: float
) -> tuple[Object, Object, Object, Object]:
    bearing = cylinder(
        "Concealed rotary bearing", (0, 0, z + 0.41), 0.195, 0.36, palette["metal"]
    )
    beam = cube(
        "Rotating bridge rail", (0, 0, z + 0.235), (1, 0.11, 0.19), palette["yellow"], 0
    )
    trolley = cube(
        "Radial hoist trolley", (0, 0, z + 0.153), (0.18, 0.16, 0.17), palette["metal"]
    )
    laser = cylinder(
        "Plumb alignment laser mount", (0, 0, z + 0.03), 0.036, 0.06, palette["metal"]
    )
    objects = (bearing, beam, trolley, laser)
    for obj in objects:
        isolate_lighting(obj)
    return objects


def move_hoist(
    layout: Record,
    state: Record,
    stop: str,
    parts: tuple[Object, Object, Object, Object],
) -> None:
    z = layout["hook_transit_mm"] / 1000
    bearing, beam, trolley, projector = parts
    cx, cy = [val * UNIT_M for val in state["pivot"]]
    px, py = [val * UNIT_M for val in state[stop]]
    dx, dy = relative(state[stop], state["pivot"])
    r = sqrt(squared((dx, dy))) * UNIT_M
    bearing.location = (cx, cy, z + 0.41)
    beam.location = ((cx + px) / 2, (cy + py) / 2, z + 0.235)
    beam.dimensions.x = r + 0.23
    beam.rotation_euler.z = atan2(dy, dx)
    trolley.location = (px, py, z + 0.153)
    projector.location = (px, py, z + 0.03)


def bounds_in_camera(
    camera: Object, scene: Scene, objects: list[Object]
) -> list[Vector]:
    return [
        world_to_camera_view(scene, camera, obj.matrix_world @ Vector(corner))
        for obj in objects
        for corner in obj.bound_box
    ]


def excludes(points: list[Vector]) -> bool:
    if all(p.z <= 0 for p in points):
        return True
    return all(p.z > 0 for p in points) and any(
        all(pred(p) for p in points)
        for pred in (
            lambda p: p.x < 0,
            lambda p: p.y < 0,
            lambda p: p.x > 1,
            lambda p: p.y > 1,
        )
    )


def inspect_floor_view(
    scene: Scene,
    camera: Object,
    capture: Capture,
    layout: Record,
    marks: dict[str, list[Object]],
    ties: dict[str, list[Object]],
    parts: tuple[Object, Object, Object, Object],
) -> Record:
    width, height = scene.render.resolution_x, scene.render.resolution_y
    view = capture.view.id
    state = layout["states"][capture.variant]
    expected = set(VISIBLE[view])
    projector = parts[-1]
    if view < 4 and not distance(projector, state[f"P{view}"]):
        raise ValueError("The visible alignment dot and hidden plumb head differ.")
    if not all(excludes(bounds_in_camera(camera, scene, [part])) for part in parts):
        raise ValueError(f"Exposed mechanism geometry in camera {view}.")
    projected = {}
    x0, y0, x1, y1 = layout["room_extent_in_tiles"]
    grid = []
    for x in range(x0 + 1, x1):
        for y in range(y0 + 1, y1):
            uv = world_to_camera_view(scene, camera, Vector((x / 2, y / 2, 0)))
            if 0.04 < uv.x < 0.96 and 0.04 < uv.y < 0.96:
                grid.append([uv.x * width, (1 - uv.y) * height, x, y])
    for name, objects in (marks | ties).items():
        if name in FEATURES[:3] and name != f"P{view}":
            continue
        obj = objects[0]
        authored = state.get(name, layout["ties"].get(name))
        if not distance(obj, authored):
            raise ValueError(f"{name} is off its registered floor centre.")
        # Use the visible centre glyph height to document parallax separately.
        marker = obj.location.copy()
        marker.z = max(piece.location.z for piece in objects if piece.type == "MESH")
        uv = world_to_camera_view(scene, camera, marker)
        floor_uv = world_to_camera_view(scene, camera, Vector((marker.x, marker.y, 0)))
        if name in expected:
            if not uv.z > 0 or not (0.015 < uv.x < 0.985 and 0.015 < uv.y < 0.985):
                raise ValueError(
                    f"{name} clipped or absent in {capture.variant} camera {view}."
                )
            projected[name] = {
                "pixel": [uv.x * width, (1 - uv.y) * height],
                "floor_pixel": [floor_uv.x * width, (1 - floor_uv.y) * height],
            }
        elif name in FEATURES and not excludes(
            bounds_in_camera(camera, scene, objects)
        ):
            raise ValueError(
                f"Unexpected original cue {name} in {capture.variant} camera {view}."
            )
    return {
        "image_size": [width, height],
        "center_projections": projected,
        "grid_projection_guide": grid,
        "all_hardware_outside_frustum": True,
        "axis_exclusions": [part.name for part in parts],
    }


def hoist(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    scene = g.scene()
    g.configure_render(
        scene, preset.width, preset.height, preset.threads, preset.samples
    )
    scene.render.image_settings.color_mode = "RGB"
    detail = request.stage != "prototype"
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.view_settings.exposure = -1.13
    colors = {
        "grout": (0.128, 0.116, 0.101),
        "metal": (0.10, 0.13, 0.14),
        "ink": (0.04, 0.042, 0.037),
        "wall": (0.47, 0.49, 0.45),
        "green": (0.065, 0.26, 0.21),
        "amber": (0.78, 0.29, 0.075),
        "violet": (0.27, 0.17, 0.41),
        "yellow": (0.89, 0.59, 0.065),
        "bolt": (0.55, 0.60, 0.61),
        "pad": (0.31, 0.48, 0.55),
        "case": (0.125, 0.176, 0.213),
        "rubber": (0.050, 0.057, 0.075),
        "cabinet": (0.20, 0.065, 0.046),
    }
    palette = {k: g.material(k, col, shader="diffuse") for k, col in colors.items()}
    palette["halo"] = g.material("Red alignment laser falloff", (1.75, 0.024, 0.023))
    palette["laser"] = g.material(
        "Bright red alignment laser center", (3.1, 0.16, 0.11)
    )
    structure(scene, layout, palette, detail)
    ties = register(layout, palette)
    marks = build_marks(scene, palette)
    offsets = {
        name: [obj.location.copy() for obj in objects]
        for name, objects in marks.items()
    }
    parts = moving_hoist(palette, layout["hook_transit_mm"] / 1000)
    extra = request.extra_clutter
    props = add_dressed_props(palette) if extra else []
    scene.world.use_nodes = True
    background = scene.world.node_tree.nodes.get("Background")
    background.inputs["Color"].default_value = (0.80, 0.84, 0.90, 1)
    background.inputs["Strength"].default_value = 0.33
    for x in (-3.0, 0.0, 3.0):
        for y in (-2.3, 2.3):
            area((x, y, 4.68), 3.8, 265)
    evaluated: dict[str, Record] = {}

    def prepare(capture: Capture) -> Scene:
        make_camera(scene, capture.view, preset)
        name, view = capture.variant, capture.view.id
        state = layout["states"][name]
        move_hoist(layout, state, f"P{min(view, 3)}", parts)
        for key, objects in marks.items():
            x, y = (v * UNIT_M for v in state[key])
            for obj, offset in zip(objects, offsets[key], strict=True):
                obj.location = (x + offset.x, y + offset.y, offset.z)
                if key in FEATURES[:3]:
                    obj.hide_render = key != f"P{view}"
        evaluated[name] = {
            "pivot": [round(v / UNIT_M) for v in parts[0].location[:2]],
            **{
                key: [round(v / UNIT_M) for v in objects[0].location[:2]]
                for key, objects in marks.items()
            },
        }
        return scene

    def inspect(state: Scene, camera: Object, capture: Capture) -> Record:
        return inspect_floor_view(state, camera, capture, layout, marks, ties, parts)

    def finish(_output: Path, captures: list[RenderedCapture]) -> Record:
        return {
            "authored_layout": layout,
            "evaluated_states": evaluated,
            "answers": {
                variant: verdict(layout["states"][variant]) for variant in evaluated
            },
            "captures_inspected": [
                {
                    "variant": row.capture.variant,
                    "view": row.capture.view.id,
                    "findings": row.findings,
                }
                for row in captures
            ],
            "background_props": [obj.name for obj in props],
        }

    return CaptureSession(prepare, inspect, finish_pool=finish)
