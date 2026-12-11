"""CPU Cycles captures of a single closed-loop display in the same physical stand."""

from math import ceil, cos, floor, pi, sin
from pathlib import Path

from bpy_extras.object_utils import world_to_camera_view
from bpy.types import Material, Object, Scene
from mathutils import Vector
import bpy

from spatial_benchmark.blender import geometry as g
from spatial_benchmark.blender.objects import area, cube, cylinder
from spatial_benchmark.dataset.authoring.spec import (
    Capture,
    CaptureSession,
    Record,
    RenderRequest,
    RenderedCapture,
)
from spatial_benchmark.dataset.case import RenderPreset

from .geometry import brass_segments, upright_segments
from .layout import CAMERAS, CORNER_M, LEVEL_XZ, PALE_UV, UNIT_M, ZERO, state_for

XYZ = tuple[float, float, float]
PALETTE = {
    "shop": (0.35, 0.27, 0.23),
    "table": (0.24, 0.135, 0.100),
    "tray": (0.18, 0.106, 0.059),
    "oak": (0.34, 0.204, 0.118),
    "dark_oak": (0.126, 0.070, 0.042),
    "liner": (0.121, 0.150, 0.115),
    "brass": (0.403, 0.168, 0.026),
    "coral": (0.66, 0.045, 0.030),
    "teal": (0.022, 0.42, 0.31),
    "graphite": (0.037, 0.049, 0.056),
    "fixture": (0.13, 0.12, 0.11),
    "plaque": (0.055, 0.056, 0.061),
    "silk": (0.92, 0.87, 0.71),
    "paper": (0.79, 0.70, 0.53),
    "jute": (0.36, 0.26, 0.13),
    "ceramic": (0.28, 0.11, 0.15),
    "ink": (0.10, 0.076, 0.055),
    "glass": (0.106, 0.243, 0.181),
}
PINS = {
    "uniform_silk": (0.91, 0.87, 0.74),
    "teal_key": (0.024, 0.63, 0.59),
    "yellow_key": (0.88, 0.61, 0.068),
    "bone_key": (0.78, 0.76, 0.54),
    "level_teal": (0.058, 0.70, 0.51),
    "level_yellow": (0.93, 0.43, 0.084),
    "level_bone": (0.76, 0.62, 0.69),
    "white": (0.93, 0.93, 0.88),
}


def palette() -> dict[str, Material]:
    return {
        **{k: g.material(k, v, shader="diffuse") for k, v in PALETTE.items()},
        **{k: g.material(k, v) for k, v in PINS.items()},
    }


def xyz(p: tuple[float, float, float]) -> XYZ:
    return (float(p[0]) * UNIT_M, float(p[1]) * UNIT_M, ZERO + float(p[2]) * UNIT_M)


def direct_visibility(obj: Object) -> Object:
    # Thin matte wires under the broad fill are shown directly. Secondary rays
    # cannot disclose the alternate topology through fixture shadows.
    obj.visible_shadow = False
    obj.visible_diffuse = False
    obj.visible_glossy = False
    obj.visible_transmission = False
    obj.visible_volume_scatter = False
    return obj


def wire(name: str, corners: list[XYZ], radius: float, mat: Material) -> Object:
    """Build the same rounded wire tube at fixed stations in every capture."""
    bends = []
    for i, b in enumerate(corners):
        a, c = Vector(corners[i - 1]), Vector(corners[(i + 1) % len(corners)])
        point = Vector(b)
        u, v = (a - point).normalized(), (c - point).normalized()
        middle = point + CORNER_M * (u + v)
        bends.append(
            [
                middle - CORNER_M * (v * cos(n * pi / 20) + u * sin(n * pi / 20))
                for n in range(11)
            ]
        )
    points = []
    pitch = 0.0078125
    for i, bend in enumerate(bends):
        p, q = bend[-1], bends[(i + 1) % len(bends)][0]
        axis = max(range(3), key=lambda j: abs(p[j] - q[j]))
        start, end = sorted((p[axis], q[axis]))
        stops = list(range(floor(start / pitch) + 1, ceil(end / pitch)))
        if p[axis] > q[axis]:
            stops.reverse()
        points.extend(bend)
        for fixed in stops:
            station = p.copy()
            station[axis] = fixed * pitch
            points.append(station)
    normal = (
        (Vector(corners[1]) - Vector(corners[0]))
        .cross(Vector(corners[2]) - Vector(corners[1]))
        .normalized()
    )
    stations = 20
    verts = []
    quads = []
    for j, p in enumerate(points):
        lead = (points[(j + 1) % len(points)] - p).normalized()
        trail = (p - points[j - 1]).normalized()
        side = (lead + trail).cross(normal).normalized()
        verts.extend(
            p
            + radius
            * (normal * cos(i * 2 * pi / stations) + side * sin(i * 2 * pi / stations))
            for i in range(stations)
        )
        following = ((j + 1) % len(points)) * stations
        first = j * stations
        quads.extend(
            (
                first + i,
                first + (i + 1) % stations,
                following + (i + 1) % stations,
                following + i,
            )
            for i in range(stations)
        )
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], quads)
    mesh.update()
    for polygon in mesh.polygons:
        polygon.use_smooth = True
    obj = bpy.data.objects.new(name, mesh)
    obj.data.materials.append(mat)
    bpy.context.collection.objects.link(obj)
    obj["wire_radius"] = radius
    obj["closed_centerline"] = True
    return direct_visibility(obj)


def text(label: str, at: XYZ, rot: XYZ, size: float, material: Material) -> Object:
    data = bpy.data.curves.new(label, "FONT")
    data.body = label
    data.size = size
    data.align_x = "CENTER"
    data.align_y = "CENTER"
    obj = bpy.data.objects.new(label, data)
    obj.location = at
    obj.rotation_euler = rot
    bpy.context.collection.objects.link(obj)
    data.materials.append(material)
    return direct_visibility(obj)


def small_disk(name: str, at: XYZ, axis: int, r: float, mat: Material) -> Object:
    obj = cylinder(name, at, r, 0.00055, mat)
    obj.rotation_euler = ((0, pi / 2, 0), (pi / 2, 0, 0), (0, 0, 0))[axis]
    return obj


def light(at: XYZ, aim: XYZ, width: float, energy: float) -> None:
    lamp = area(at, width, energy)
    lamp.rotation_euler = (
        (Vector(aim) - lamp.location).to_track_quat("-Z", "Y").to_euler()
    )


def bench(m: dict[str, Material], clutter: bool) -> tuple[list[XYZ], list[XYZ]]:
    cube(
        "Timber shop counter",
        (0, 0.06, ZERO - 0.096),
        (1.20, 1.10, 0.033),
        m["table"],
        0.012,
    )
    cube(
        "Bead shop painted wall", (0, 0.47, 1.21), (1.65, 0.035, 0.90), m["shop"], 0.003
    )
    cube(
        "Warm neutral side wall", (0.73, 0, 1.13), (0.029, 1.09, 0.92), m["shop"], 0.003
    )
    cube(
        "Scale storage ledge",
        (0, 0.37, 1.05),
        (0.92, 0.17, 0.016),
        m["dark_oak"],
        0.005,
    )
    cube(
        "Display stand base",
        (0, 0, ZERO - 0.081),
        (0.493, 0.374, 0.016),
        m["oak"],
        0.006,
    )
    cube(
        "Green felt recess",
        (0, 0, ZERO - 0.072),
        (0.474, 0.354, 0.004),
        m["liner"],
        0.003,
    )
    cube(
        "Front frame rail",
        (0, -0.183, ZERO - 0.067),
        (0.483, 0.016, 0.024),
        m["tray"],
        0.002,
    )
    cube(
        "Rear tray rail",
        (0, 0.182, ZERO - 0.066),
        (0.485, 0.016, 0.027),
        m["tray"],
        0.002,
    )
    # Calibration screws stay outside the measurement silhouettes.
    plans = []
    for (x, y), key in zip(
        PALE_UV, ("teal_key", "yellow_key", "bone_key"), strict=True
    ):
        p = xyz((x, y, -2.53))
        small_disk("Inlaid plan key", p, 2, 0.0033, m[key])
        plans.append(p)
    levels = []
    for (x, z), key in zip(
        LEVEL_XZ, ("level_teal", "level_yellow", "level_bone"), strict=True
    ):
        p = xyz((x, -7.69, z))
        y_front = p[1]
        cube(
            "Stand upright front datum rail",
            (p[0], y_front + 0.004, ZERO + 0.028),
            (0.012, 0.008, 0.213),
            m["tray"],
            0.002,
        )
        small_disk("Round elevation datum in the front rail", p, 1, 0.0036, m[key])
        levels.append(p)

    if clutter:
        for i, (x, y) in enumerate(
            (
                (0.278, 0.116),
                (0.306, 0.079),
                (0.312, 0.016),
                (-0.275, -0.119),
                (-0.263, 0.109),
                (-0.279, 0.154),
            )
        ):
            cup = cylinder(
                f"Open bead cup {i}",
                (x, y, ZERO - 0.075),
                0.017,
                0.021,
                m["ceramic" if i % 2 == 0 else "glass"],
            )
            cup.rotation_euler.z = 0.21 * i
            for j in range(7):
                bpy.ops.mesh.primitive_uv_sphere_add(
                    segments=10,
                    ring_count=8,
                    radius=0.0028,
                    location=(
                        x + 0.009 * cos(j * 1.7),
                        y + 0.008 * sin(j * 1.7),
                        ZERO - 0.061 + 0.0005 * (j % 2),
                    ),
                )
                bpy.context.object.data.materials.append(
                    m[("paper", "coral", "teal", "silk")[j % 4]]
                )
        for i, (x, y, z) in enumerate(
            ((0.278, -0.133, -0.060), (0.278, 0.149, -0.053), (-0.259, 0.193, -0.057))
        ):
            reel = cylinder(
                "Thread spool",
                (x, y, ZERO + z),
                0.014,
                0.031,
                m["paper" if i == 1 else "jute"],
            )
            reel.rotation_euler.y = (i % 2) * pi / 2
        tag = cube(
            "Folded price card",
            (0.255, 0.190, ZERO - 0.066),
            (0.064, 0.037, 0.0026),
            m["paper"],
            0.0006,
        )
        tag.rotation_euler.z = 0.18
    return plans, levels


def brackets(m: dict[str, Material]) -> Record:
    # Left glass-fronted trim covers both brass levels in the side registration
    # camera while leaving an actual finite window for the graphite labels.
    rail_x = -0.210
    for z, height in ((-0.010, 0.091), (0.073, 0.025)):
        cube(
            "Left label-window timber shutter",
            (rail_x, 0.037, ZERO + z),
            (0.008, 0.243, height),
            m["oak"],
            0.002,
        )
    for y in (-0.063, 0.137):
        cube(
            "Label-window upright",
            (rail_x, y, ZERO + 0.04),
            (0.009, 0.012, 0.127),
            m["tray"],
            0.002,
        )

    # This clamp conceals the ribbon closure in the overall and elevation
    # cameras while the long white split tails still protrude into the plan.
    cube(
        "Fixed overhead knot visor",
        (-0.0725, -0.098, ZERO + 0.096),
        (0.030, 0.033, 0.006),
        m["dark_oak"],
        0.001,
    )
    for x in (-0.089, -0.056):
        cube(
            "Cantilever over the ribbon guard",
            (x, -0.145, ZERO + 0.096),
            (0.003, 0.104, 0.006),
            m["tray"],
            0.0008,
        )
    cube(
        "Front locator hides either knot from the survey camera",
        (-0.0725, -0.178, ZERO + 0.031),
        (0.032, 0.006, 0.143),
        m["tray"],
        0.0015,
    )
    for z in (-0.017, 0.071):
        small_disk(
            "Front locator screw", (-0.0725, -0.183, ZERO + z), 1, 0.0027, m["paper"]
        )

    # Two opposed viewing guards are actual opaque wood. The macro guard has
    # open bores around both south rails while masking the background hoops.
    cube(
        "Interior label-view blocker",
        (-0.104, -0.025, ZERO + 0.049),
        (0.004, 0.042, 0.164),
        m["tray"],
        0.001,
    )
    x_back = -0.021
    y_range = (-0.171, 0.028)
    z_holes = ((-0.0033, 0.0033), (0.0717, 0.0783))
    for low, high in (
        (-0.039, z_holes[0][0]),
        (z_holes[0][1], z_holes[1][0]),
        (z_holes[1][1], 0.120),
    ):
        cube(
            "Inner macro light shield",
            (x_back, sum(y_range) / 2, ZERO + (low + high) / 2),
            (0.0025, y_range[1] - y_range[0], high - low),
            m["tray"],
            0.0006,
        )
    for lo, hi in z_holes:
        for left, right in ((y_range[0], -0.1033), (-0.0967, y_range[1])):
            cube(
                "Macro shield hoop pass-through edge",
                (x_back, (left + right) / 2, ZERO + (lo + hi) / 2),
                (0.0025, right - left, hi - lo),
                m["tray"],
                0.0004,
            )
    cube(
        "Ribbon station signature bearing foot",
        (-0.067, -0.110, ZERO - 0.021),
        (0.088, 0.044, 0.008),
        m["oak"],
        0.002,
    )
    for y in (-0.129, -0.091):
        cube(
            "Squared ribbon station foot block",
            (-0.066, y, ZERO - 0.018),
            (0.048, 0.005, 0.015),
            m["oak"],
            0.0008,
        )

    for x, y, z, size in (
        (-0.204, 0.090, -0.054, (0.010, 0.009, 0.032)),
        (-0.126, -0.148, -0.054, (0.010, 0.009, 0.030)),
        (0.199, -0.024, 0.002, (0.005, 0.012, 0.070)),
        (0.025, 0.073, -0.054, (0.009, 0.008, 0.030)),
        (0.149, 0.099, -0.040, (0.006, 0.011, 0.077)),
        (0.100, 0.050, 0.005, (0.006, 0.010, 0.135)),
    ):
        cube("Open cradle notch support", (x, y, ZERO + z), size, m["fixture"], 0.001)
    return {
        "fore_clamp": True,
        "plan_visor": True,
        "side_aperture_z": [0.0355, 0.0605],
        "bearing_foot": True,
    }


def label_tags(node: Record, m: dict[str, Material]) -> Record:
    placements = {
        "coral": ((0.140, -0.028, ZERO + 0.116), 1),
        "teal": ((0.025, -0.002, ZERO + 0.114), 1),
        "gray_x": ((-0.203, 0.090, ZERO + 0.046), 0),
        "gray_y": ((-0.127, -0.012, ZERO + 0.046), 0),
    }
    result = {}
    for name, (point, axis) in placements.items():
        label = node["hoops"][name]["tag"]
        x, y, z = point
        if axis == 0:
            plaque = cube(
                "Dark graphite rail inventory tag",
                point,
                (0.0013, 0.016, 0.015),
                m["plaque"],
                0.0005,
            )
            letter = (x - 0.00073, y, z)
            rot = (pi / 2, 0, -pi / 2)
            # Same clip body on both graphite rails. Its flanged end reaches
            # around the rod next to the adjoining high bend or rail.
            reach = 0.0033 if name == "gray_x" else 0.0020
            cube(
                "Stainless tab foot against graphite tube",
                (x + reach / 2, y, z + 0.008),
                (0.003 + reach, 0.0034, 0.011),
                m["fixture"],
                0.0004,
            )
            small_disk(
                "Graphite tag fastener",
                (x - 0.00080, y, z + 0.0057),
                0,
                0.0012,
                m["paper"],
            )
        else:
            plaque = cube(
                "Colour hoop inventory tag",
                point,
                (0.013, 0.0012, 0.011),
                m["plaque"],
                0.0004,
            )
            letter = (x, y - 0.00068, z)
            rot = (pi / 2, 0, 0)
            cube(
                "Colour label hanger",
                (x, y + 0.0024, z + 0.006),
                (0.002, 0.007, 0.009),
                m["fixture"],
                0.0004,
            )
        text(label, letter, rot, 0.009 if axis == 0 else 0.0073, m["white"])
        result[name] = {
            "label": label,
            "center": point,
            "flat_face_axis": axis,
            "attached_to": name,
            "plaque_name": plaque.name,
        }
    return result


def ribbon(node: Record, m: dict[str, Material]) -> Record:
    x, y = map(float, node["ribbon_anchor"])
    x, y, z = xyz((x, y, node["brass"][node["tagged"]]["z"]))
    verts = [
        (x + delta, y + 0.00245 * cos(t * pi / 24), z + 0.00245 * sin(t * pi / 24))
        for delta in (-0.0055, 0.0055)
        for t in range(48)
    ]
    quads = [(i, (i + 1) % 48, (i + 1) % 48 + 48, i + 48) for i in range(48)]
    # The white fabric band is a continuous collar around the chosen wire,
    # with the visible clinch and two attached unprinted tails.
    for s in (-1, 1):
        start = len(verts)
        verts.extend(
            (
                (x + s * 0.001, y - 0.0030, z + 0.0009),
                (x + s * 0.004, y - 0.0040, z + 0.0005),
                (x + s * 0.008, y - 0.0270, z - 0.0067),
                (x + s * 0.005, y - 0.0260, z - 0.0092),
            )
        )
        quads.append(tuple(range(start, start + 4)))
    mesh = bpy.data.meshes.new("Loop and ribbon tails geometry")
    mesh.from_pydata(verts, [], quads)
    obj = bpy.data.objects.new("White ribbon visibly tied onto chosen rail", mesh)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(m["uniform_silk"])
    solid = obj.modifiers.new("Thin white cloth thickness", "SOLIDIFY")
    solid.thickness = 0.0011
    direct_visibility(obj)
    bpy.ops.mesh.primitive_uv_sphere_add(
        segments=24,
        ring_count=12,
        radius=1.0,
        location=(x - 0.002, y - 0.0040, z + 0.0011),
    )
    knot = bpy.context.object
    knot.name = "White ribbon knot spanning the collar and cloth tails"
    knot.scale = (0.0048, 0.0031, 0.0026)
    knot.data.materials.append(m["uniform_silk"])
    direct_visibility(knot)
    return {
        "carrier": node["tagged"],
        "anchor": [x, y, z],
        "closed_collar": True,
        "material": "silk",
    }


def session(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    notes = {}

    def prepare(capture: Capture) -> Scene:
        role, state = state_for(capture.variant, capture.view.id)
        node = layout["worlds"][state]
        state_scene = g.scene()
        width, height = (
            (1040, 1510)
            if role == 4 and request.stage != "prototype"
            else (preset.width, preset.height)
        )
        g.configure_render(
            state_scene,
            width,
            height,
            preset.threads,
            request.samples or preset.samples,
        )
        state_scene.cycles.use_denoising = False
        state_scene.cycles.max_bounces = 2
        state_scene.cycles.diffuse_bounces = 0
        state_scene.view_settings.view_transform = "Standard"
        state_scene.render.image_settings.color_mode = "RGB"
        if role == 4 and request.stage != "prototype":
            sensor = state_scene.render
            sensor.use_border = True
            sensor.use_crop_to_border = True
            # Exclude a peripheral reflection off the shield without cropping
            # either threading site or the lower bearing foot.
            sensor.border_min_x = 0.14
            sensor.border_max_x = 1.0
            sensor.border_min_y = 0.0
            sensor.border_max_y = 1.0
        state_scene.world.use_nodes = True
        state_scene.world.node_tree.nodes["Background"].inputs[
            "Strength"
        ].default_value = 0.32
        mats = palette()
        light((-0.37, -0.49, 1.44), (0, 0, ZERO), 0.65, 24)
        light((0.35, 0.21, 1.31), (0, 0, ZERO), 0.54, 15)
        light((-0.28, -0.04, 1.095), (-0.07, -0.105, ZERO + 0.023), 0.20, 1.6)
        plan, elev = bench(mats, request.extra_clutter or preset.background_clutter)
        guards = brackets(mats)
        tubes = {}
        for keys, outline in (
            (node["brass"], brass_segments),
            (node["hoops"], upright_segments),
        ):
            for name, entry in keys.items():
                material = mats[
                    name
                    if name in ("coral", "teal")
                    else ("brass" if name in node["brass"] else "graphite")
                ]
                rect = [xyz(p) for p, _ in outline(entry)]
                live = wire(name, rect, layout["wire_radius_unit"] * UNIT_M, material)
                tubes[name] = {
                    "outline": rect,
                    "radius": live["wire_radius"],
                    "closed": live["closed_centerline"],
                    "frame": entry,
                }
        labels = label_tags(node, mats)
        tied = ribbon(node, mats)
        eye, aim, scale, quadrants = CAMERAS[role]
        camera = g.perspective(eye, aim, 50)
        camera.name = capture.view.name
        camera.data.type = "ORTHO"
        camera.data.ortho_scale = scale
        camera.data.clip_start = 0.0008
        if quadrants is not None:
            camera.rotation_euler = tuple(i * pi / 2 for i in quadrants)
        notes[capture.view.id] = {
            "role": role,
            "state": state,
            "shape_witnesses": tubes,
            "ribbon": tied,
            "labels": labels,
            "guards": guards,
            "plan_anchors_xyz": plan,
            "level_anchors_xyz": elev,
            "same_physical_scene": True,
        }
        return state_scene

    def inspect(state_scene: Scene, camera: Object, capture: Capture) -> Record:
        info = notes[capture.view.id]
        w, h = state_scene.render.resolution_x, state_scene.render.resolution_y
        info["size_px"] = [w, h]
        info["camera_type"] = camera.data.type
        if state_scene.render.use_crop_to_border:
            info["sensor_region_x"] = [state_scene.render.border_min_x, 1.0]
        for k in ("plan", "level"):
            uv = [
                world_to_camera_view(state_scene, camera, Vector(p))
                for p in info[f"{k}_anchors_xyz"]
            ]
            info[f"{k}_markers_pixel_receipt"] = [
                [round(w * p.x, 4), round(h * (1 - p.y), 4)] for p in uv
            ]
        return info

    def finish(_root: Path, captures: list[RenderedCapture]) -> Record:
        return {
            "stage": request.stage,
            "authored_layout": layout,
            "captures": [
                {
                    "variant": r.capture.variant,
                    "view": r.capture.view.id,
                    "path": r.capture.relative_path.as_posix(),
                    "sha256": r.sha256,
                    "findings": r.findings,
                }
                for r in captures
            ],
        }

    return CaptureSession(prepare, inspect, finish_pool=finish)
