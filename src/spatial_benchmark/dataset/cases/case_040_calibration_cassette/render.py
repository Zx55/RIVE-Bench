"""CPU Blender stations with registered film and keyed guide captures."""

from __future__ import annotations

import math
from pathlib import Path

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector
import numpy as np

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

from .layout import (
    CHART_CENTER_Z,
    CHART_X0,
    CHART_Z0,
    ORTHO_WIDTH,
    SPAN_M,
    UNIT_M,
    capture_key,
    record_for,
)

Obj = bpy.types.Object
Scene = bpy.types.Scene
Mat = bpy.types.Material
XYZ = tuple[float, float, float]
AXIS_NAMES = ("WIDTH", "DEPTH", "HEIGHT")
AXIS_COLORS = ((0.96, 0.38, 0.018), (0.017, 0.68, 0.53), (0.47, 0.235, 0.91))
DETACHED_BACK_Y = 0.014
CHART_Y = 0.0
DARK_BACK = (0.011, 0.028, 0.035)


def fixed_materials() -> dict[str, Mat]:
    colors = {
        "steel": (0.23, 0.275, 0.278),
        "steel-dark": (0.035, 0.054, 0.063),
        "eyelet": (0.28, 0.33, 0.34),
        "paint": (0.13, 0.20, 0.22),
        "table": (0.27, 0.24, 0.18),
        "wall": (0.41, 0.45, 0.43),
        "clutter": (0.22, 0.14, 0.081),
        "blue": (0.048, 0.15, 0.24),
    }
    result = {
        name: g.material(name, rgb, shader="diffuse") for name, rgb in colors.items()
    }
    result.update(
        {
            "back": g.material("Deep opaque jig lining", DARK_BACK),
            "yellow": g.material("Yellow calibration gauge", (0.96, 0.48, 0.008)),
            "letter": g.material("Legible engraved labels", (0.64, 0.72, 0.69)),
            "dark-letter": g.material("Dark fine printing", (0.026, 0.034, 0.038)),
            "badge": g.material("Pale guide plaques", (0.74, 0.71, 0.52)),
            **{
                f"axis-{axis}": g.material(name, rgb)
                for axis, (name, rgb) in enumerate(
                    zip(AXIS_NAMES, AXIS_COLORS, strict=True)
                )
            },
        }
    )
    return result


def caption(
    name: str, body: str, xyz: XYZ, size: float, material: Mat, align: str = "LEFT"
) -> Obj:
    curve = bpy.data.curves.new(name, "FONT")
    curve.body = body
    curve.size = size
    curve.align_x = align
    curve.align_y = "CENTER"
    obj = bpy.data.objects.new(name, curve)
    obj.location = xyz
    obj.rotation_euler.x = math.pi / 2
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(material)
    return obj


def face_mesh(name: str, vertices: list[XYZ], surface: Mat) -> Obj:
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(vertices, [], [tuple(range(len(vertices)))])
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    mesh.materials.append(surface)
    return obj


def plate_point(u: float, v: float, y: float = CHART_Y) -> XYZ:
    return (CHART_X0 + u * UNIT_M, y, CHART_Z0 + v * UNIT_M)


def calibration(spec: Record, palette: dict[str, Mat]) -> None:
    """Physical square zero caps, triangle tips, and the equal datum pitch."""
    axis_h, axis_v = spec["axis_h"], spec["axis_v"]
    hmat, vmat = palette[f"axis-{axis_h}"], palette[f"axis-{axis_v}"]
    x0, z0 = CHART_X0, CHART_Z0
    xmin, xmax, zmin, zmax = x0, x0 + SPAN_M, z0, z0 + SPAN_M
    y, zx, xv = -0.009, zmin - 0.028, xmin - 0.032
    cube("Widthwise physical datum rail", (0, y, zx), (SPAN_M, 0.001, 0.0019), hmat, 0)
    cube(
        "Vertical physical datum rail",
        (xv, y, CHART_CENTER_Z),
        (0.0019, 0.001, SPAN_M),
        vmat,
        0,
    )
    for index in range(6):
        p = index * UNIT_M
        cube(
            f"Even pitch on horizontal datum {index}",
            (xmin + p, y - 0.001, zx),
            (0.0014, 0.0009, 0.010),
            hmat,
            0,
        )
        cube(
            f"Even pitch on vertical datum {index}",
            (xv, y - 0.001, zmin + p),
            (0.010, 0.0009, 0.0014),
            vmat,
            0,
        )
    direction = -1 if spec["flip_h"] else 1
    zero_x, tip_x = (xmax, xmin) if direction < 0 else (xmin, xmax)
    cube(
        "Horizontal square zero",
        (zero_x, y - 0.002, zx),
        (0.011, 0.001, 0.011),
        hmat,
        0,
    )
    cube("Vertical square zero", (xv, y - 0.002, zmin), (0.011, 0.001, 0.011), vmat, 0)
    face_mesh(
        "Horizontal triangular high end",
        [
            (tip_x, y - 0.003, zx),
            (tip_x - 0.014 * direction, y - 0.003, zx - 0.009),
            (tip_x - 0.014 * direction, y - 0.003, zx + 0.009),
        ],
        hmat,
    )
    face_mesh(
        "Vertical triangular high end",
        [
            (xv, y - 0.003, zmax),
            (xv - 0.009, y - 0.003, zmax - 0.014),
            (xv + 0.009, y - 0.003, zmax - 0.014),
        ],
        vmat,
    )
    caption(
        "Horizontal engraved axis name",
        AXIS_NAMES[axis_h],
        (0, y, zx - 0.019),
        0.011,
        hmat,
        "CENTER",
    )
    obj = caption(
        "Vertical engraved axis name",
        AXIS_NAMES[axis_v],
        (xv - 0.016, y, CHART_CENTER_Z),
        0.0105,
        vmat,
        "CENTER",
    )
    obj.rotation_euler.y = -math.pi / 2


def surround(palette: dict[str, Mat], decorated: bool) -> None:
    cube("Wall panel", (0, 0.60, 1.35), (3.4, 0.12, 1.8), palette["wall"])
    cube("Lab worktop", (0, 0.27, 0.895), (2.2, 0.92, 0.052), palette["table"])
    cube(
        "Inspection chart housing",
        (0, 0.044, CHART_CENTER_Z),
        (0.619, 0.072, 0.605),
        palette["steel-dark"],
        0.008,
    )
    for x in (-0.298, 0.298):
        for z in (0.933, 1.501):
            screw = cylinder(
                "Fixture retaining fastener",
                (x, 0.002, z),
                0.0044,
                0.004,
                palette["eyelet"],
            )
            screw.rotation_euler.x = math.pi / 2
            cube(
                "Fastener slot",
                (x, -0.0008, z),
                (0.006, 0.0005, 0.0008),
                palette["steel-dark"],
                0,
            )
    if decorated:
        cube(
            "Left bin sidewall",
            (-0.42, 0.135, 0.978),
            (0.17, 0.20, 0.12),
            palette["blue"],
        )
        cube(
            "Left drawer grip",
            (-0.386, 0.029, 0.977),
            (0.078, 0.026, 0.011),
            palette["eyelet"],
        )
        for x, w in ((0.382, 0.056), (0.441, 0.039)):
            cube(
                "Notebook",
                (x, 0.189, 0.927),
                (w, 0.105, 0.014),
                palette["clutter"],
                0.003,
            )
        for z in (1.03, 1.105):
            cube("Wall rail", (0.64, 0.514, z), (0.26, 0.023, 0.015), palette["steel"])


def photospec(role: int, palette: dict[str, Mat]) -> Record:
    spec = record_for(role)
    kind = (
        "TRANSMISSION   /   PARALLEL BEAM"
        if spec["kind"] == "film"
        else "KEYED SEATING FACE   /   OUTSIDE"
    )
    caption(
        "Exposure or device label",
        kind,
        (-0.247, 0.003, 1.500),
        0.0128,
        palette["letter"],
    )
    caption(
        "Physical station name",
        spec["title"],
        (0.247, 0.002, 1.500),
        0.017,
        palette["letter"],
        "RIGHT",
    )
    calibration(spec, palette)
    return spec


def hidden_spheres(
    node: Record, radius: float, palette: dict[str, Mat]
) -> tuple[list[Obj], XYZ]:
    origin = (3.0, 2.1, 0.76)
    result = []
    for index, point in enumerate(node["balls"]):
        xyz = tuple(a + p * UNIT_M for a, p in zip(origin, point, strict=True))
        bpy.ops.mesh.primitive_uv_sphere_add(
            segments=32, ring_count=16, radius=radius * UNIT_M, location=xyz
        )
        obj = bpy.context.object
        obj.name = f"Internal steel witness {index + 1}"
        obj.data.materials.append(palette["eyelet"])
        obj.hide_render = True
        result.append(obj)
    return result, origin


def sphere_design(
    spheres: list[Obj], origin: XYZ
) -> list[tuple[float, float, float, float]]:
    bpy.context.view_layer.update()
    evaluated = bpy.context.evaluated_depsgraph_get()
    output = []
    for obj in spheres:
        mesh = obj.evaluated_get(evaluated)
        centers = tuple(
            round((mesh.matrix_world.translation[k] - origin[k]) / UNIT_M, 4)
            for k in range(3)
        )
        radius = round(
            max((mesh.matrix_world.to_3x3() @ v.co).length for v in mesh.data.vertices)
            / UNIT_M,
            4,
        )
        output.append((*centers, radius))
    return output


def attenuation(
    spheres: list[tuple[float, float, float, float]],
    spec: Record,
    crop: tuple[float, float, float, float] | None = None,
) -> tuple[np.ndarray, list[tuple[float, float, float]]]:
    """Parallel rays integrate exact path lengths through the evaluated spheres."""
    width = 1200 if crop is None else 420
    # UV coordinates increase up, unlike PNG rows.
    left, bottom, right, top = crop or (0.0, 0.0, 5.0, 5.0)
    u = np.linspace(left, right, width, dtype=np.float32)
    v = np.linspace(bottom, top, width, dtype=np.float32)
    plane = np.zeros((width, width), dtype=np.float32)
    spots = []
    for sphere in spheres:
        cx, cy, radius = sphere[spec["axis_h"]], sphere[spec["axis_v"]], sphere[3]
        if spec["flip_h"]:
            cx = 5.0 - cx
        spots.append((cx, cy, radius))
    for cx, cy, radius in sorted(spots):
        chord2 = radius * radius - ((u[None, :] - cx) ** 2 + (v[:, None] - cy) ** 2)
        plane += 2 * np.sqrt(np.maximum(chord2, 0))
    density = 1 - np.exp(-5.2 * plane)
    rgba = np.empty((width, width, 4), dtype=np.float32)
    rgba[:, :, 0] = 0.009 + density * 0.60
    rgba[:, :, 1] = 0.026 + density * 0.73
    rgba[:, :, 2] = 0.031 + density * 0.69
    rgba[:, :, 3] = 1
    return rgba, sorted(spots)


def monitor(
    name: str,
    pixels: np.ndarray,
    x0: float,
    z0: float,
    width: float,
    y: float,
) -> Obj:
    image = bpy.data.images.new(
        name,
        width=pixels.shape[1],
        height=pixels.shape[0],
        alpha=True,
        float_buffer=True,
    )
    image.colorspace_settings.name = "Non-Color"
    image.pixels.foreach_set(np.ascontiguousarray(pixels).ravel())
    image.update()
    material = g.material(name, (0.0, 0.0, 0.0))
    node = material.node_tree.nodes.new("ShaderNodeTexImage")
    node.image = image
    node.interpolation = "Linear"
    emission = next(n for n in material.node_tree.nodes if n.type == "EMISSION")
    material.node_tree.links.new(node.outputs[0], emission.inputs["Color"])
    corners = [
        (x0, y, z0),
        (x0 + width, y, z0),
        (x0 + width, y, z0 + width),
        (x0, y, z0 + width),
    ]
    obj = face_mesh(name, corners, material)
    uv = obj.data.uv_layers.new(name="Frozen calibrated film")
    for i, coord in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
        uv.data[i].uv = coord
    return obj


def labeled_carrier(
    node: Record, spec: Record, layout: Record, palette: dict[str, Mat]
) -> list[Record]:
    thickness = layout["guide_plate_thickness_units"] * UNIT_M
    radius = layout["guide_aperture_radius_units"] * UNIT_M
    carrier = cube(
        "Seated 3 mm independent carrier",
        (0, thickness / 2, CHART_CENTER_Z),
        (SPAN_M, thickness, SPAN_M),
        palette["steel"],
        0,
    )
    cube(
        "Dark jig lining, no cassette contents on this station",
        (0, DETACHED_BACK_Y, CHART_CENTER_Z),
        (0.503, 0.004, 0.503),
        palette["back"],
        0,
    )
    results = []
    for letter, endpoints in node["guides"].items():
        original = endpoints[spec["end"]]
        plotted = 5 - original[0] if spec["flip_h"] else original[0]
        position = plate_point(plotted, original[2], 0)
        bpy.ops.mesh.primitive_cylinder_add(
            vertices=128,
            radius=radius,
            depth=0.14,
            location=position,
            rotation=(math.pi / 2, 0, 0),
        )
        cutter = bpy.context.object
        boolean = carrier.modifiers.new(f"True oversized aperture {letter}", "BOOLEAN")
        boolean.object = cutter
        boolean.operation = "DIFFERENCE"
        bpy.context.view_layer.objects.active = carrier
        bpy.ops.object.modifier_apply(modifier=boolean.name)
        bpy.data.objects.remove(cutter, do_unlink=True)
        x, y, z = position
        radii = radius, radius + 0.0036
        ring_vertices = [
            (
                x + r * math.cos(2 * math.pi * k / 96),
                -0.0011,
                z + r * math.sin(2 * math.pi * k / 96),
            )
            for r in radii
            for k in range(96)
        ]
        faces = [(k, (k + 1) % 96, (k + 1) % 96 + 96, k + 96) for k in range(96)]
        ring = bpy.data.meshes.new(f"Aperture lip mesh {letter}")
        ring.from_pydata(ring_vertices, [], faces)
        rim = bpy.data.objects.new(f"Fixed-facing aperture {letter}", ring)
        bpy.context.collection.objects.link(rim)
        rim.data.materials.append(palette["eyelet"])
        cube(
            f"Guide plaque {letter}",
            (x, -0.0017, z + 0.062),
            (0.034, 0.002, 0.022),
            palette["badge"],
            0.002,
        )
        caption(
            f"Guide name {letter}",
            letter,
            (x, -0.0031, z + 0.062),
            0.018,
            palette["dark-letter"],
            "CENTER",
        )
        results.append(
            {
                "letter": letter,
                "metric_chart_center": position,
                "radius_m": radius,
                "axis": [0, 1, 0],
                "plate_thickness_m": thickness,
            }
        )
    gauge_r = layout["gauge_radius_units"] * UNIT_M
    x, y, z = 0.324, 0.019, 1.219
    cylinder(
        "Reference round gauge shaft", (x, y, z), gauge_r, 0.134, palette["yellow"]
    )
    for dz in (-0.067, 0.067):
        bpy.ops.mesh.primitive_uv_sphere_add(
            segments=48, ring_count=24, radius=gauge_r, location=(x, y, z + dz)
        )
        bpy.context.object.name = "Reference gauge round end"
        bpy.context.object.data.materials.append(palette["yellow"])
    caption(
        "Bracketed gauge reference caption",
        "GAUGE",
        (x, -0.036, 1.093),
        0.012,
        palette["yellow"],
        "CENTER",
    )
    return results


def context_scene(
    palette: dict[str, Mat], spheres: list[tuple[float, float, float, float]]
) -> None:
    """Closed cassette and one cropped, unregistered inspection preview."""
    cube("Work table", (0.0, 0.15, 0.875), (1.55, 0.90, 0.067), palette["table"])
    cube(
        "Closed cassette shell",
        (-0.27, 0.21, 1.16),
        (0.52, 0.52, 0.52),
        palette["steel-dark"],
        0.012,
    )
    cube(
        "Opaque front cassette lid",
        (-0.27, -0.059, 1.16),
        (0.512, 0.026, 0.50),
        palette["paint"],
        0.012,
    )
    cube(
        "Serial badge channel",
        (-0.27, -0.075, 1.247),
        (0.19, 0.005, 0.034),
        palette["badge"],
        0.003,
    )
    caption(
        "Serial badge",
        "SCAN  /  07",
        (-0.27, -0.08, 1.247),
        0.020,
        palette["dark-letter"],
        "CENTER",
    )
    for x in (-0.441, -0.102):
        cube(
            "Lid lock",
            (x, -0.083, 1.14),
            (0.039, 0.039, 0.089),
            palette["steel"],
            0.008,
        )
    for x in (-0.438, -0.105):
        cube(
            "Lid grab bar fastener",
            (x, -0.085, 1.311),
            (0.021, 0.047, 0.023),
            palette["steel"],
            0.004,
        )
    cube(
        "Cassette transport handle",
        (-0.271, -0.121, 1.311),
        (0.35, 0.019, 0.020),
        palette["steel"],
        0.009,
    )
    cube(
        "Operator console housing",
        (0.224, 0.077, 1.155),
        (0.35, 0.19, 0.358),
        palette["steel-dark"],
        0.018,
    )
    cube(
        "Console under-bracket",
        (0.224, 0.056, 0.96),
        (0.11, 0.13, 0.14),
        palette["steel"],
        0.010,
    )
    pixels, _ = attenuation(spheres, record_for(5), (2.53, 3.53, 3.47, 4.47))
    monitor(
        "Single unregistered side preview crop", pixels, 0.095, 1.063, 0.257, -0.020
    )
    caption(
        "Console window marking",
        "PREVIEW",
        (0.095, -0.026, 1.343),
        0.018,
        palette["letter"],
    )
    caption(
        "Console descriptor",
        "DETAIL  VIEW",
        (0.095, -0.026, 1.024),
        0.012,
        palette["letter"],
    )
    for x in (0.270, 0.303, 0.339):
        button = cylinder(
            "Console key", (x, -0.022, 1.015), 0.010, 0.008, palette["eyelet"]
        )
        button.rotation_euler.x = math.pi / 2
    cube(
        "Closed small toolbox",
        (0.48, 0.236, 0.964),
        (0.252, 0.191, 0.128),
        palette["blue"],
    )
    cube(
        "Folded wipes",
        (0.06, -0.167, 0.92),
        (0.174, 0.079, 0.024),
        palette["clutter"],
        0.006,
    )
    cube("Rear wall", (0, 0.76, 1.45), (3.4, 0.08, 2.2), palette["wall"])


def inspect_camera(scene: Scene, camera: Obj, role: int) -> list[list[float]]:
    if role == 6:
        return []
    points = [
        plate_point(x, z) for x, z in ((0.0, 0.0), (5.0, 0.0), (0.0, 5.0), (5.0, 5.0))
    ]
    frames = []
    for point in points:
        uv = world_to_camera_view(scene, camera, Vector(point))
        if not (0.06 < uv.x < 0.94 and 0.06 < uv.y < 0.94 and uv.z > 0):
            raise ValueError(f"Inspection chart center clipped in {camera.name}: {uv}.")
        frames.append(
            [
                round(uv.x * scene.render.resolution_x, 5),
                round((1 - uv.y) * scene.render.resolution_y, 5),
            ]
        )
    return frames


def session(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    audit: Record = {}

    def prepare_capture(capture: Capture) -> Scene:
        role, state = capture_key(capture.variant, capture.view.id)
        scene = g.scene()
        g.configure_render(
            scene,
            preset.width,
            preset.height,
            preset.threads,
            request.samples or preset.samples,
        )
        scene.render.image_settings.color_mode = "RGB"
        scene.cycles.use_denoising = False
        scene.cycles.max_bounces = 2
        scene.cycles.diffuse_bounces = 1
        scene.cycles.glossy_bounces = 0
        scene.view_settings.view_transform = "Standard"
        scene.world.use_nodes = True
        background = scene.world.node_tree.nodes.get("Background")
        background.inputs["Color"].default_value = (0.89, 0.93, 0.98, 1)
        background.inputs["Strength"].default_value = 0.24
        front = area((-0.5, -0.75, 1.92), 0.85, 53)
        front.rotation_euler = (
            (Vector((0, 0, 1.2)) - front.location).to_track_quat("-Z", "Y").to_euler()
        )
        fill = area((0.55, -0.54, 1.61), 0.62, 25)
        fill.rotation_euler = (
            (Vector((0, 0, 1.24)) - fill.location).to_track_quat("-Z", "Y").to_euler()
        )

        palette = fixed_materials()
        node = layout["worlds"][state]
        bodies, origin = hidden_spheres(node, layout["ball_radius_units"], palette)
        actual = sphere_design(bodies, origin)
        camera = g.perspective(
            capture.view.eye, capture.view.look_at, capture.view.lens_mm
        )
        camera.name = capture.view.name
        if role == 6:
            camera.data.lens = 48
            context_scene(palette, actual)
            audit[capture.view.id] = {
                "role": role,
                "state": state,
                "same_stage_opaque_shell": True,
                "preview_source_plane": "depth_height",
                "preview_bounds_chart": [2.53, 3.53, 3.47, 4.47],
                "bodies": actual,
            }
            return scene

        camera.data.type = "ORTHO"
        camera.data.ortho_scale = ORTHO_WIDTH
        surround(palette, request.extra_clutter or preset.background_clutter)
        spec = photospec(role, palette)
        if spec["kind"] == "film":
            pixels, spots = attenuation(actual, spec)
            monitor(
                f"Transmission film {spec['title']}",
                pixels,
                CHART_X0,
                CHART_Z0,
                SPAN_M,
                CHART_Y,
            )
            findings = {
                "projected_spots": spots,
                "projection": "orthographic analytic chord attenuation from evaluated mesh spheres",
            }
        else:
            findings = {
                "guides": labeled_carrier(node, spec, layout, palette),
                "carrier_is_detached": True,
                "opaque_jig_backing_y": DETACHED_BACK_Y,
            }
        audit[capture.view.id] = {
            "role": role,
            "state": state,
            "bodies": actual,
            **findings,
        }
        return scene

    def inspect_capture(scene: Scene, camera: Obj, capture: Capture) -> Record:
        details = audit[capture.view.id]
        return details | {
            "chart_corners_px": inspect_camera(scene, camera, details["role"]),
            "camera_type": camera.data.type,
            "native_size": [scene.render.resolution_x, scene.render.resolution_y],
        }

    def finish_pool(output: Path, captures: list[RenderedCapture]) -> Record:
        return {
            "stage": request.stage,
            "authored_layout": layout,
            "captures": [
                {
                    "variant": row.capture.variant,
                    "view": row.capture.view.id,
                    "sha256": row.sha256,
                    "path": row.capture.relative_path.as_posix(),
                    "findings": row.findings,
                }
                for row in captures
            ],
        }

    return CaptureSession(prepare_capture, inspect_capture, finish_pool=finish_pool)
