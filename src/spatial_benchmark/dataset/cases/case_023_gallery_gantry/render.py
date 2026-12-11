"""Build the covered gantry, then audit the evaluated camera and mechanism."""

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
from spatial_benchmark.dataset.cases.case_023_gallery_gantry.layout import (
    ARM_Y,
    CAPTURES,
    FRAME,
    HEAD_Z,
    LANDMARKS,
    LEAD_ORIGIN,
    RAIL_Z,
    SOCKETS,
    WIDTH,
    feasible,
    geometry,
    head,
    result,
)

Scene, Obj, Mat = bpy.types.Scene, bpy.types.Object, bpy.types.Material
XYZ = tuple[float, float, float]
RGB = tuple[float, float, float]
COLORS = {
    "wall": (0.53, 0.48, 0.40),
    "floor": (0.32, 0.30, 0.26),
    "oxide": (0.32, 0.34, 0.31),
    "cast": (0.16, 0.20, 0.19),
    "steel": (0.39, 0.44, 0.42),
    "black": (0.062, 0.071, 0.065),
    "ivory": (0.80, 0.78, 0.67),
    "orange": (0.62, 0.22, 0.063),
    "brass": (0.77, 0.56, 0.28),
    "blue": (0.06, 0.23, 0.49),
    "A": (0.49, 0.08, 0.068),
    "B": (0.10, 0.32, 0.22),
    "C": (0.63, 0.30, 0.074),
    "D": (0.12, 0.22, 0.48),
}


def paint(name: str, color: RGB, textured: bool) -> Mat:
    material = bpy.data.materials.new(name)
    material.diffuse_color = (*color, 1)
    material.use_nodes = True
    nodes = material.node_tree.nodes
    surface = nodes.get("Principled BSDF")
    surface.inputs["Base Color"].default_value = (*color, 1)
    surface.inputs["Roughness"].default_value = 0.78
    surface.inputs["Specular IOR Level"].default_value = 0.16
    if textured:
        grain = nodes.new("ShaderNodeTexNoise")
        grain.inputs["Scale"].default_value = 155
        grain.inputs["Detail"].default_value = 2
        bump = nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = 0.11
        bump.inputs["Distance"].default_value = 0.009
        links = material.node_tree.links
        links.new(grain.outputs["Fac"], bump.inputs["Height"])
        links.new(bump.outputs["Normal"], surface.inputs["Normal"])
    return material


def text(
    name: str, phrase: str, pt: XYZ, size: float, color: Mat, top: bool = False
) -> Obj:
    curve = bpy.data.curves.new(name, "FONT")
    curve.body = phrase
    curve.align_x = "CENTER"
    curve.size = size
    curve.materials.append(color)
    obj = bpy.data.objects.new(name, curve)
    bpy.context.collection.objects.link(obj)
    obj.location = pt
    if not top:
        obj.rotation_euler.x = pi / 2
    return obj


def disc(
    name: str, pt: XYZ, radius: float, depth: float, color: Mat, top: bool = False
) -> Obj:
    obj = cylinder(name, pt, radius, depth, color)
    if not top:
        obj.rotation_euler.x = pi / 2
    return obj


def aligned(name: str, start: XYZ, end: XYZ, thickness: float, color: Mat) -> Obj:
    path = Vector(end) - Vector(start)
    center = tuple((a + b) / 2 for a, b in zip(start, end, strict=True))
    body = cube(
        name, center, (thickness, thickness, path.length + thickness / 2), color, 0.001
    )
    body.rotation_euler = path.to_track_quat("Z", "Y").to_euler()
    return body


def fittings(materials: dict[str, Mat], dressed: bool, extra: bool) -> None:
    m = materials
    cube("Gallery service wall", (3.11, 1.295, 1.78), (6.9, 0.12, 3.56), m["wall"], 0)
    cube("Gallery floor", (3.11, -1.40, -0.06), (8.0, 5.9, 0.12), m["floor"], 0)
    cube(
        "Lower opaque fascia",
        (3.11, 0.09, 2.105),
        (4.98, 0.12, 0.81),
        m["oxide"],
        0.008,
    )
    cube(
        "Middle slot baffle", (3.11, 0.10, 2.68), (4.98, 0.14, 0.206), m["oxide"], 0.006
    )
    cube(
        "Upper slot baffle", (3.11, 0.10, 2.964), (4.98, 0.14, 0.206), m["oxide"], 0.005
    )
    cube(
        "Continuous overhead safety hood",
        (3.11, 0.502, 3.062),
        (5.02, 1.497, 0.096),
        m["oxide"],
        0.006,
    )
    cube(
        "Orange rim datum stripe",
        (3.11, 0, 3.114),
        (4.94, 0.020, 0.003),
        m["orange"],
        0,
    )
    for x in (0.65, 5.57):
        cube(
            "Fixed cabinet end skin",
            (x, 0.60, 2.39),
            (0.052, 1.09, 1.35),
            m["oxide"],
            0.005,
        )
        cube(
            "Fixed gallery support leg",
            (x, 0.96, 0.89),
            (0.12, 0.12, 1.78),
            m["cast"],
            0.004,
        )
    cube(
        "Under-rail internal screen",
        (3.11, 1.09, 2.33),
        (4.91, 0.045, 1.31),
        m["black"],
        0,
    )
    for z_mm in RAIL_Z:
        z = z_mm / 1000
        for dz in (-0.043, 0.043):
            cube(
                "Linear guide bar",
                (3.11, -0.020, z + dz),
                (4.77, 0.066, 0.037),
                m["steel"],
                0.004,
            )
        cube(
            "Brush-sealed drive slot",
            (3.11, 0.076, z),
            (4.80, 0.017, 0.049),
            m["black"],
            0,
        )
        for x in range(900, 5480, 247):
            disc(
                "Guide fastener",
                (x / 1000, -0.057, z - 0.043),
                0.011,
                0.004,
                m["black"],
            )

    for n, landmark in zip((1, 3), LANDMARKS, strict=True):
        x = landmark / 1000
        cube(
            "Front fixed stud plate",
            (x, 0.013, 2.15),
            (0.117, 0.018, 0.087),
            m["black"],
            0.007,
        )
        cube(
            "Roof fixed stud plate",
            (x, 0.106, 3.117),
            (0.117, 0.087, 0.008),
            m["black"],
            0.006,
        )
        for step in range(-(n // 2), n // 2 + 1):
            mx = x + 0.032 * step
            disc("Front brass stud", (mx, 0.000, 2.15), 0.010, 0.009, m["brass"])
            disc(
                "Roof brass stud",
                (mx, 0.106, 3.126),
                0.010,
                0.009,
                m["brass"],
                top=True,
            )
    text(
        "Service plaque",
        "EXHIBIT SERVICE GANTRY",
        (4.13, 0.024, 1.94),
        0.058,
        m["black"],
    )

    cube(
        "Test bench surface",
        (4.36, -0.662, 1.468),
        (2.46, 1.03, 0.055),
        m["cast"],
        0.019,
    )
    cube(
        "Bench socket field",
        (4.36, -0.640, 1.495),
        (2.38, 0.705, 0.012),
        m["steel"],
        0.008,
    )
    cube(
        "Opaque bench front apron",
        (4.36, -1.185, 1.523),
        (2.46, 0.044, 0.165),
        m["cast"],
        0.005,
    )
    for x, y in product((3.24, 5.47), (-1.06, -0.258)):
        cube(
            "Bench rectangular leg",
            (x, y, 0.73),
            (0.058, 0.058, 1.46),
            m["cast"],
            0.006,
        )
    for letter, (x_mm, depth) in SOCKETS.items():
        x, y = x_mm / 1000, -depth / 1000
        cube(
            f"Socket {letter} color plate",
            (x, y, 1.506),
            (0.151, 0.125, 0.012),
            m[letter],
            0.008,
        )
        disc(
            f"Socket {letter} sleeve", (x, y, 1.523), 0.042, 0.032, m["ivory"], top=True
        )
        disc(
            f"Socket {letter} center",
            (x, y, 1.5375),
            0.023,
            0.005,
            m["black"],
            top=True,
        )
        text(
            f"Socket {letter} plaque",
            letter,
            (x, y - 0.094, 1.504),
            0.051,
            m["black"],
            top=True,
        )
    cube(
        "Lead display plate",
        (3.690, -1.074, 1.495),
        (1.23, 0.144, 0.023),
        m["ivory"],
        0.007,
    )
    text(
        "Lead caption",
        "FLEXIBLE TEST LEAD",
        (3.63, -1.132, 1.508),
        0.039,
        m["black"],
        top=True,
    )

    if dressed:
        for x in range(720, 5530, 350):
            for z in (1.77, 2.40):
                disc(
                    "Access cover rivet", (x / 1000, 0.024, z), 0.009, 0.008, m["steel"]
                )
        for x in (1.29, 2.57, 4.86):
            cube(
                "Fixed fascia panel seam",
                (x, 0.028, 2.058),
                (0.004, 0.004, 0.62),
                m["cast"],
                0,
            )
    if extra:
        for x, y in ((2.37, -0.42), (5.92, -0.74)):
            cube(
                "Tool case storage stand",
                (x, y, 0.549),
                (0.49, 0.46, 1.098),
                m["oxide"],
                0.017,
            )
            cube("Transit case", (x, y, 1.238), (0.40, 0.40, 0.28), m["cast"], 0.026)
            cube(
                "Rubber case carry handle",
                (x, y, 1.395),
                (0.19, 0.052, 0.036),
                m["black"],
                0.012,
            )
        for x in (5.316, 5.389, 5.462):
            cube(
                "Unused insulated test clip",
                (x, -1.086, 1.533),
                (0.06, 0.052, 0.043),
                m["oxide"],
                0.01,
            )


def moving(
    state: Record, phase: int, m: dict[str, Mat]
) -> tuple[list[Obj], list[Obj], Record]:
    exposed = []
    enclosed = []
    points = {}
    selected = state["owner"]
    target = head(state, phase) / 1000
    for index, badge in enumerate(("diamond", "round")):
        x = state["stops"][phase][index] / 1000
        z, depth = RAIL_Z[index] / 1000, ARM_Y[index] / 1000
        exposed.append(
            cube(
                f"{badge} carriage body",
                (x, -0.086, z),
                (0.242, 0.127, 0.154),
                m["cast"],
                0.009,
            )
        )
        if index == 0:
            part = cube(
                "diamond face stamp",
                (x, -0.154, z),
                (0.049, 0.008, 0.049),
                m["ivory"],
                0.001,
            )
            part.rotation_euler.y = pi / 4
        else:
            part = disc("round face stamp", (x, -0.154, z), 0.033, 0.008, m["ivory"])
        exposed.append(part)
        exposed.append(
            cube(
                f"{badge} vertical carriage datum",
                (x, -0.156, z - 0.046),
                (0.007, 0.008, 0.023),
                m["brass"],
                0.001,
            )
        )
        points[badge] = [x, -0.159, z]
        enclosed.append(
            aligned(
                f"Hidden {badge} drive stub",
                (x, -0.030, z),
                (x, depth, z),
                0.030,
                m["cast"],
            )
        )
        enclosed.append(
            aligned(
                f"Hidden {badge} upright",
                (x, depth, z),
                (x, depth, 2.035),
                0.030,
                m["cast"],
            )
        )
        if index == selected:
            enclosed.extend(
                (
                    aligned(
                        f"Hidden {badge} rigid X beam",
                        (x, depth, 2.035),
                        (target, depth, 2.035),
                        0.036,
                        m["cast"],
                    ),
                    aligned(
                        f"Hidden {badge} cheek",
                        (target, depth, 2.035),
                        (target, depth, 1.802),
                        0.032,
                        m["cast"],
                    ),
                    aligned(
                        f"Hidden {badge} cross-depth return",
                        (target, depth, 1.802),
                        (target, 0.066, 1.802),
                        0.032,
                        m["cast"],
                    ),
                )
            )
    exposed.append(
        aligned(
            "Head suspension spindle",
            (target, 0.066, 1.805),
            (target, 0.066, 1.585),
            0.030,
            m["steel"],
        )
    )
    exposed.append(
        cube(
            "Striped head housing",
            (target, 0.058, 1.54),
            (0.120, 0.108, 0.128),
            m["ivory"],
            0.008,
        )
    )
    exposed.append(
        cube(
            "Head identification stripe",
            (target, 0.002, 1.510),
            (0.111, 0.006, 0.012),
            m["blue"],
            0.001,
        )
    )
    exposed.append(
        disc(
            "Striped head connector sleeve",
            (target, 0.005, 1.54),
            0.039,
            0.010,
            m["black"],
        )
    )
    exposed.append(
        disc(
            "Blue head connector center", (target, 0.000, 1.54), 0.021, 0.004, m["blue"]
        )
    )
    points["head"] = [target, -0.002, HEAD_Z / 1000]

    u, y = (v / 1000 for v in LEAD_ORIGIN)
    v = u + state["lead"] / 1000
    exposed.append(
        aligned(
            "Flexible blue test lead", (u, y, 1.538), (v, y, 1.538), 0.012, m["blue"]
        )
    )
    for label, x in (("lead_left", u), ("lead_right", v)):
        exposed.append(
            disc(
                f"{label} brass test peg",
                (x, y, 1.535),
                0.019,
                0.022,
                m["brass"],
                top=True,
            )
        )
        exposed.append(
            disc(f"{label} cable tip", (x, y, 1.550), 0.009, 0.009, m["blue"], top=True)
        )
        points[label] = [x, y, 1.555]

    return exposed, enclosed, points


def view_ray(scene: Scene, camera: Obj, point: XYZ) -> str:
    direction = camera.matrix_world.to_quaternion() @ Vector((0.0, 0.0, -1.0))
    start = Vector(point) - direction * 10.0
    found, _, _, _, hit, _ = scene.ray_cast(
        bpy.context.evaluated_depsgraph_get(), start, direction, distance=10.014
    )
    return hit.name if found else ""


def pixel(scene: Scene, camera: Obj, point: XYZ) -> list[float]:
    x, y, _ = world_to_camera_view(scene, camera, Vector(point))
    return [
        round(x * scene.render.resolution_x, 3),
        round((1 - y) * scene.render.resolution_y, 3),
    ]


def box_limits(obj: Obj) -> tuple[list[float], list[float]]:
    corners = [obj.matrix_world @ Vector(corner) for corner in obj.bound_box]
    return (
        [min(c[i] for c in corners) for i in range(3)],
        [max(c[i] for c in corners) for i in range(3)],
    )


def arm_clearance(hidden: list[Obj]) -> float:
    groups = [
        [
            box_limits(part)
            for part in hidden
            if part.name.startswith(f"Hidden {carrier}")
        ]
        for carrier in ("diamond", "round")
    ]
    return min(
        max(max(p_low[i] - q_high[i], q_low[i] - p_high[i]) for i in range(3))
        for (p_low, p_high), (q_low, q_high) in product(*groups)
    )


def direct_runs(scene: Scene, head_x: float) -> dict[str, str]:
    source = Vector((head_x, 0.0, HEAD_Z / 1000))
    depsgraph = bpy.context.evaluated_depsgraph_get()
    hits = {}
    for letter, (x, depth) in SOCKETS.items():
        target = Vector((x / 1000, -depth / 1000, HEAD_Z / 1000))
        segment = target - source
        direction = segment.normalized()
        hit, _, _, _, obj, _ = scene.ray_cast(
            depsgraph,
            source + 0.02 * direction,
            direction,
            distance=segment.length - 0.07,
        )
        hits[letter] = obj.name if hit else "clear"
    return hits


def lighting(scene: Scene) -> None:
    scene.world.use_nodes = True
    ambient = scene.world.node_tree.nodes.get("Background")
    ambient.inputs["Color"].default_value = (0.83, 0.84, 0.85, 1)
    ambient.inputs["Strength"].default_value = 0.34
    for location, aim, size, power in (
        ((2.4, -3.4, 4.5), (3.1, 0, 2.0), 4.8, 430),
        ((4.7, -1.1, 4.8), (4.1, -0.5, 1.8), 3.2, 180),
    ):
        lamp = area(location, size, power)
        lamp.rotation_euler = (
            (Vector(aim) - lamp.location).to_track_quat("-Z", "Y").to_euler()
        )


def make_gantry(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    if layout != geometry():
        raise ValueError("The renderer must use the frozen gantry geometry.")
    scene = g.scene()
    g.configure_render(
        scene, preset.width, preset.height, preset.threads, preset.samples
    )
    scene.render.image_settings.color_mode = "RGB"
    scene.cycles.max_bounces = 3
    scene.cycles.caustics_reflective = False
    dressed = request.stage != "prototype"
    materials = {
        name: paint(name, color, dressed and name in {"wall", "oxide", "floor"})
        for name, color in COLORS.items()
    }
    fittings(materials, dressed, dressed and request.extra_clutter)
    lighting(scene)
    parts: list[Obj] = []
    witness: Record = {}

    def prepare(capture: Capture) -> Scene:
        key, role = CAPTURES[capture.view.id]
        state = layout["states"][capture.variant][key]
        if not feasible(state):
            raise ValueError("The installed arm exceeds its mechanical allowance.")
        for obj in parts:
            bpy.data.objects.remove(obj, do_unlink=True)
        parts.clear()
        phase = min(role - 1, 2)
        visible, hidden, marks = moving(state, phase, materials)
        parts.extend((*visible, *hidden))
        witness.clear()
        witness.update({"marks": marks, "hidden": hidden})
        eye, aim, width, height = FRAME[role]
        scene.render.resolution_y = height
        view = scene.objects.get(capture.view.name)
        if view is None:
            view = g.perspective(eye, aim, capture.view.lens_mm)
            view.name = capture.view.name
            view.data.type = "ORTHO"
            view.data.ortho_scale = width
            if role == 4:
                view.rotation_euler = (0.0, 0.0, 0.0)
        return scene

    def inspect(scene: Scene, cam: Obj, capture: Capture) -> Record:
        key, role = CAPTURES[capture.view.id]
        state = layout["states"][capture.variant][key]
        phase = min(role - 1, 2)
        target = head(state, phase) / 1000
        marks = witness["marks"].copy()
        if role == 4:
            marks.update(
                {
                    letter: [x / 1000, -y / 1000, 1.54]
                    for letter, (x, y) in SOCKETS.items()
                }
            )
            marks["rim"] = [4.21, 0.0, 3.116]
        for label, x in zip(("one", "three"), LANDMARKS, strict=True):
            marks[label] = (
                [x / 1000, 0.106, 3.1305] if role == 4 else [x / 1000, -0.005, 2.15]
            )
        wanted = (
            ("one", "three", "rim", "A", "B", "C", "D", "lead_left", "lead_right")
            if role == 4
            else ("one", "three", "diamond", "round")
        )
        if role in (1, 2):
            wanted = (*wanted, "head")
        hits = {label: view_ray(scene, cam, tuple(marks[label])) for label in wanted}
        expected = {
            "one": "Roof brass stud" if role == 4 else "Front brass stud",
            "three": "Roof brass stud" if role == 4 else "Front brass stud",
            "rim": "Orange rim datum stripe",
            "diamond": "diamond face stamp",
            "round": "round face stamp",
            "head": "Blue head connector center",
            "lead_left": "lead_left cable tip",
            "lead_right": "lead_right cable tip",
            **{letter: f"Socket {letter} center" for letter in SOCKETS},
        }
        if any(not name.startswith(expected[label]) for label, name in hits.items()):
            raise ValueError(f"A source cue is not visible in {role}/{key}: {hits}.")

        head_points = list(
            product((target - 0.061, target + 0.061), (-0.006, 0.113), (1.473, 1.613))
        )
        projected = [pixel(scene, cam, point) for point in head_points]
        crop_excludes = all(point[1] > scene.render.resolution_y for point in projected)
        roof_hits = (
            [view_ray(scene, cam, point) for point in head_points] if role == 4 else []
        )
        if role == 3 and not crop_excludes:
            raise ValueError(
                "The entire final head housing must be below the high crop."
            )
        if role == 4 and any(
            "hood" not in hit.lower() and "rim" not in hit.lower() for hit in roof_hits
        ):
            raise ValueError(
                f"The overhead image missed the physical hood over the head: {roof_hits}."
            )
        clearance = arm_clearance(witness["hidden"])
        if clearance <= 0:
            raise ValueError("The evaluated mounting arms overlap.")
        hidden_hits = []
        for obj in witness["hidden"]:
            corners = [tuple(obj.matrix_world @ Vector(c)) for c in obj.bound_box]
            center = tuple(obj.location)
            probes = [center, *corners]
            hidden_hits.extend(
                view_ray(scene, cam, p)
                for p in probes
                if (
                    0 <= pixel(scene, cam, p)[0] < WIDTH
                    and 0 <= pixel(scene, cam, p)[1] < scene.render.resolution_y
                )
            )
        if any(hit.startswith("Hidden") for hit in hidden_hits):
            raise ValueError(
                f"A hidden rigid link is directly exposed in {key}/{role}."
            )
        clearance_rays = direct_runs(scene, target) if role in (3, 4) else {}
        if any(hit != "clear" for hit in clearance_rays.values()):
            raise ValueError(f"A straight connector run is blocked: {clearance_rays}.")
        return {
            "key": key,
            "role": role,
            "head_x_mm": head(state, phase),
            "marks": {
                label: pixel(scene, cam, tuple(marks[label])) for label in wanted
            },
            "hits": hits,
            "head_y_bounds_px": [
                min(p[1] for p in projected),
                max(p[1] for p in projected),
            ],
            "head_crop_excluded": crop_excludes,
            "roof_hits": roof_hits,
            "arm_occlusion_samples": len(hidden_hits),
            "arm_depth_channels_mm": list(ARM_Y),
            "arm_clearance_mm": round(1000 * clearance, 3),
            "connector_runs": clearance_rays,
            "native_size": [WIDTH, scene.render.resolution_y],
            "projection": cam.data.type,
            "scale_m": cam.data.ortho_scale,
            "axis": list(cam.matrix_world.to_quaternion() @ Vector((0.0, 0.0, -1.0))),
        }

    def finish(_: Path, captures: list[RenderedCapture]) -> Record:
        return {
            "authored_layout": layout,
            "stage": request.stage,
            "extra_clutter": request.extra_clutter,
            "answers": {
                variant: {key: result(state) for key, state in rows.items()}
                for variant, rows in layout["states"].items()
            },
            "captures_inspected": [
                {
                    "variant": row.capture.variant,
                    "view": row.capture.view.id,
                    "path": row.capture.relative_path.as_posix(),
                    "data": row.findings,
                    "sha256": row.sha256,
                    "camera": row.camera,
                }
                for row in captures
            ],
        }

    return CaptureSession(prepare, inspect_capture=inspect, finish_pool=finish)
