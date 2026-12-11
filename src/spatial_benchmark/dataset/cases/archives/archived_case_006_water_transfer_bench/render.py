"""Render and inspect the shared water bench in fixed original and control cameras."""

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
from spatial_benchmark.dataset.cases.archives.archived_case_006_water_transfer_bench.fixtures import (
    CAP_RADIUS,
    RAIL_FACE,
    RECEIVER_FRONT,
    WATER_MARK_Y,
    capped_ports,
    drilled_plate,
    hose_supply,
    materials,
    sealed_caps,
    set_level,
    vessel,
)
from spatial_benchmark.dataset.cases.archives.archived_case_006_water_transfer_bench.layout import (
    CAPTURES,
    COLORS,
    FRAME,
    PORT_X_BY_HEIGHT,
    fills_ok,
    score,
)

Scene, Obj, Mat = bpy.types.Scene, bpy.types.Object, bpy.types.Material


def room(m: dict[str, Mat], dressed: bool, clutter: bool) -> None:
    cube("Test bay wall", (0.95, 0.71, 1.53), (5.8, 0.10, 3.06), m["wall"], 0.006)
    cube("Sealed shop floor", (0.98, -0.8, -0.047), (5.5, 3.1, 0.094), m["floor"], 0)
    cube(
        "Continuous utility rack frame",
        (0.96, 0.415, 0.33),
        (3.53, 0.06, 0.13),
        m["rack"],
        0.013,
    )
    for x in (-0.46, 0.39, 1.29, 2.53):
        cube(
            "Rack vertical upright",
            (x, 0.47, 0.88),
            (0.060, 0.06, 1.76),
            m["rack"],
            0.008,
        )
        cube("Anchor shoe", (x, 0.42, 0.015), (0.15, 0.20, 0.03), m["rack"], 0.004)
    cube(
        "Lower bench splash guard",
        (0.96, 0.30, 0.50),
        (3.43, 0.07, 0.058),
        m["enamel"],
        0.005,
    )
    if dressed:
        for offset in (-0.43, 0.81, 2.64):
            cube(
                "Wall panel seam",
                (offset, 0.654, 1.39),
                (0.004, 0.004, 2.76),
                m["panel"],
                0,
            )
    if clutter:
        cube(
            "Absorbent-pad shelf",
            (1.22, 0.235, 1.247),
            (0.255, 0.20, 0.034),
            m["rack"],
            0.008,
        )
        for offset in range(3):
            cube(
                "Clean stacked spill pads",
                (1.186, 0.259, 1.266 + 0.014 * offset),
                (0.14, 0.12, 0.014),
                m["seam"],
                0.004,
            )
        cube(
            "Spare fittings case",
            (1.00, 0.225, 0.057),
            (0.21, 0.13, 0.113),
            m["poly"],
            0.010,
        )
        cube(
            "Spare case latch",
            (1.00, 0.151, 0.077),
            (0.042, 0.020, 0.028),
            m["lightmetal"],
            0.002,
        )
        for x in (-0.385, 2.635):
            cylinder(
                "Capped cleaning container", (x, 0.32, 0.615), 0.047, 0.12, m["clay"]
            )
            cylinder(
                "Cleaning container lid", (x, 0.32, 0.687), 0.043, 0.023, m["rack"]
            )
    scene = bpy.context.scene
    scene.world.use_nodes = True
    world = scene.world.node_tree.nodes.get("Background")
    world.inputs["Color"].default_value = (0.71, 0.80, 0.86, 1)
    world.inputs["Strength"].default_value = 0.24
    for eye, size, energy in (
        ((-0.8, -1.8, 2.65), 1.9, 330),
        ((2.35, -1.1, 2.36), 1.50, 247),
    ):
        lamp = area(eye, size, energy)
        direction = Vector((0.99, 0.0, 0.96)) - lamp.location
        lamp.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()


def rails(z_values: list[int], m: dict[str, Mat]) -> dict[int, Obj]:
    marks = {}
    for level in z_values:
        z = level / 1000
        cube(
            "Continuous datum rail channel",
            (1.06, RAIL_FACE + 0.028, z),
            (3.82, 0.056, 0.054),
            m["rail"],
            0.003,
        )
        marks[level] = cube(
            f"Level scribe at {level}",
            (1.06, RAIL_FACE - 0.002, z),
            (3.79, 0.005, 0.004),
            m["seam"],
            0,
        )
        for x in (-0.48, 0.39, 1.26, 2.49):
            bolt = cylinder(
                "Rack fastener",
                (x, RAIL_FACE - 0.002, z + 0.017),
                0.007,
                0.011,
                m["lightmetal"],
            )
            bolt.rotation_euler.x = pi / 2
    return marks


def camera_size(
    scene: Scene, capture: Capture, original: int, preset: RenderPreset
) -> Obj:
    _, _, width, height = FRAME[original]
    scene.render.resolution_x = preset.width
    scene.render.resolution_y = height
    view = capture.view
    camera = scene.objects.get(view.name)
    if camera is None:
        camera = g.perspective(view.eye, view.look_at, view.lens_mm)
        camera.name = view.name
        camera.data.type = "ORTHO"
        camera.data.ortho_scale = width
    return camera


def pixel(scene: Scene, camera: Obj, point: Point) -> list[float]:
    q = world_to_camera_view(scene, camera, Vector(point))
    return [
        round(q.x * scene.render.resolution_x, 4),
        round((1 - q.y) * scene.render.resolution_y, 4),
    ]


def front_hits(scene: Scene, point: Point, *, transparent: tuple[str, ...] = ()) -> str:
    depsgraph = bpy.context.evaluated_depsgraph_get()
    x, y, z = point
    for _ in range(18):
        origin = Vector((x, y, z))
        hit, location, _, _, obj, _ = scene.ray_cast(
            depsgraph, origin, Vector((0.0, 1.0, 0.0)), distance=7
        )
        if not hit:
            return "none"
        if obj.name not in transparent:
            return obj.name
        y = location.y + 0.00004
    raise ValueError("The evaluation ray did not leave the clear front pane.")


def surface_height(obj: Obj) -> float:
    return max((obj.matrix_world @ Vector(corner)).z for corner in obj.bound_box)


def water_bench(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    scene = g.scene()
    g.configure_render(
        scene, preset.width, preset.height, preset.threads, preset.samples
    )
    scene.render.image_settings.color_mode = "RGB"
    scene.cycles.max_bounces = 7
    scene.cycles.transmission_bounces = 6
    scene.cycles.glossy_bounces = 2
    scene.cycles.caustics_reflective = False
    scene.cycles.caustics_refractive = False
    m = materials()
    room(m, request.stage != "prototype", request.extra_clutter)
    datum = rails(layout["rack_reference_heights"], m)
    states = layout["states"]
    stations = {name: x / 1000 for name, x in layout["station_x_mm"].items()}
    drilled_plate(
        "Common drip deck around the three fixture bores",
        (0.97, 0.085, 0.494),
        (3.49, 0.84, 0.026),
        [((x, -0.16, 0.494), 0.036) for x in stations.values()],
        m["enamel"],
    )
    tanks = {
        name: vessel(
            name,
            x,
            layout["vessel_inner_floor_z_mm"][name] / 1000,
            m,
            name != "receiver",
            layout["vessel_footprint_mm2"][name] / 1_000_000,
        )
        for name, x in stations.items()
    }
    shapes = {
        name: hose_supply(name, stations[name], stations["receiver"], m)
        for name in ("triangle", "ring")
    }
    spares = sealed_caps(stations, m)
    initial = states["base"]["base"]
    plugs = capped_ports(
        m, {COLORS[key]: height for key, height in initial["port_elevations"].items()}
    )

    def prepare(capture: Capture) -> Scene:
        state_id, original = CAPTURES[capture.view.id]
        state = states[capture.variant][state_id]
        camera_size(scene, capture, original, preset)
        for name, tank in tanks.items():
            level = (
                state["receiver_height_mm"]
                if name == "receiver"
                else state[f"{name}_height"]
            )
            set_level(tank, level)
        for name, objects in shapes.items():
            for obj in objects:
                obj.hide_render = name != state["link"]
                obj.hide_set(obj.hide_render)
            spares[name].hide_render = name == state["link"]
            spares[name].hide_set(spares[name].hide_render)
        for letter, height in state["port_elevations"].items():
            plugs[str(height)].data.materials[0] = m[COLORS[letter]]
        return scene

    def inspect(scene: Scene, cam: Obj, capture: Capture) -> Record:
        state_id, original = CAPTURES[capture.view.id]
        state = states[capture.variant][state_id]
        heights = {
            name: round(1000 * surface_height(tank.water))
            for name, tank in tanks.items()
        }
        marks = {}
        for level in datum:
            x = -0.30 if original == 1 else 1.31
            marks[f"rail_{level}"] = pixel(
                scene, cam, (x, RAIL_FACE - 0.004, datum[level].location.z)
            )
        cue_hits = {}
        if original == 1:
            for name in ("triangle", "ring"):
                tank = tanks[name]
                z = heights[name] / 1000
                x = stations[name]
                marks[name] = pixel(scene, cam, (x, WATER_MARK_Y, z))
                cue_hits[name] = front_hits(
                    scene, (x, -4, z - 0.020), transparent=(tank.pane.name,)
                )
        elif original == 2:
            active = state["link"]
            for name, x in stations.items():
                marks[name] = pixel(scene, cam, (x, -0.18, 0.277))
                cue_hits[name] = front_hits(scene, (x, -4, 0.277))
            center_x = (stations[active] + stations["receiver"]) / 2
            cue_hits["hose"] = front_hits(scene, (center_x, -4, 0.095))
        else:
            for key, height in state["port_elevations"].items():
                z = plugs[str(height)].location.z
                x = PORT_X_BY_HEIGHT[height]
                for suffix, add in (
                    ("", 0),
                    ("_top", CAP_RADIUS),
                    ("_bottom", -CAP_RADIUS),
                ):
                    marks[key + suffix] = pixel(
                        scene, cam, (x, RECEIVER_FRONT - 0.036, z + add)
                    )
                cue_hits[key] = front_hits(scene, (x, -4, z))
            cue_hits["hidden_surface"] = front_hits(
                scene, (stations["receiver"], -4, heights["receiver"] / 1000)
            )
        normal = cam.matrix_world.to_quaternion() @ Vector((0, 0, -1))
        delta = abs(
            pixel(scene, cam, (0.7, -0.25, 1.19))[1]
            - pixel(scene, cam, (0.7, 0.43, 1.19))[1]
        )
        return {
            "original": original,
            "state": state_id,
            "levels_mm": heights,
            "hydrated_steady_model": fills_ok(layout, state),
            "plugs": {
                key: plugs[str(z)].data.materials[0].name
                for key, z in state["port_elevations"].items()
            },
            "water_inside_receiver": original != 3
            or cue_hits["hidden_surface"].startswith("receiver front opaque shell"),
            "cue_hits": cue_hits,
            "marks": marks,
            "projection_type": cam.data.type,
            "projection_width_m": cam.data.ortho_scale,
            "view_axis": [round(value, 7) for value in normal],
            "height_parallax_px": delta,
            "native_size": [scene.render.resolution_x, scene.render.resolution_y],
        }

    def finish(output: Path, rendered: list[RenderedCapture]) -> Record:
        return {
            "authored_layout": layout,
            "stage": request.stage,
            "extra_clutter": request.extra_clutter,
            "answers": {
                variant: {
                    key: score(value, layout["opening_radius_mm"])
                    for key, value in alternatives.items()
                }
                for variant, alternatives in states.items()
            },
            "captures_inspected": [
                {
                    "variant": item.capture.variant,
                    "view": item.capture.view.id,
                    "camera": item.camera,
                    "sha256": item.sha256,
                    "path": item.capture.relative_path.as_posix(),
                    "findings": item.findings,
                }
                for item in rendered
            ],
        }

    return CaptureSession(prepare, inspect_capture=inspect, finish_pool=finish)
