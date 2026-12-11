"""CPU garden profile photographs with four physically separate terrace walks."""

from argparse import ArgumentParser
from math import cos, pi, sin, tau
from pathlib import Path

import bpy
from mathutils import Vector

from spatial_benchmark.blender import geometry as g
from spatial_benchmark.blender.objects import cube, cylinder
from spatial_benchmark.dataset.authoring.spec import (
    Capture,
    CaptureSession,
    Record,
    RenderedCapture,
    RenderRequest,
)
from spatial_benchmark.dataset.case import RenderPreset

from .layout import (
    CAMERAS,
    CAPTURE_WORLDS,
    FINISH,
    LANTERN_LEVELS,
    START,
    START_SIGN_Y,
    VIEWS,
    WORLDS,
    Z0,
    Walk,
    walks,
)


COLORS = {
    "soil": (0.30, 0.263, 0.196),
    "grass": (0.22, 0.285, 0.143),
    "green": (0.13, 0.227, 0.095),
    "stone": (0.44, 0.405, 0.31),
    "sill": (0.49, 0.454, 0.36),
    "stone_line": (0.32, 0.296, 0.22),
    "deck": (0.51, 0.35, 0.184),
    "riser": (0.43, 0.274, 0.13),
    "band": (0.73, 0.623, 0.38),
    "blue": (0.077, 0.28, 0.42),
    "clay": (0.45, 0.136, 0.081),
    "moss": (0.112, 0.28, 0.092),
    "ochre": (0.57, 0.34, 0.052),
    "border": (0.24, 0.19, 0.086),
    "ink": (0.76, 0.75, 0.61),
    "roof": (0.16, 0.192, 0.13),
    "bronze": (0.16, 0.112, 0.063),
    "brass": (0.58, 0.376, 0.105),
    "globe": (0.67, 0.61, 0.42),
    "grass_shade": (0.12, 0.252, 0.098),
    "fern": (0.15, 0.288, 0.094),
    "flowers": (0.44, 0.194, 0.12),
}
WIDTH = 1.20
JOINT_WIDTH = 0.055
STONE_Z = 0.125
STEPS_PER_RUN = 8


def palette(dressed: bool) -> dict:
    result = {
        key: g.material(key, rgb, shader="diffuse") for key, rgb in COLORS.items()
    }
    if dressed:
        node_tree = result["deck"].node_tree
        diffuse = node_tree.nodes.get("Diffuse BSDF")
        coords = node_tree.nodes.new("ShaderNodeTexCoord")
        stretch = node_tree.nodes.new("ShaderNodeVectorMath")
        stretch.operation = "MULTIPLY"
        stretch.inputs[1].default_value = (1.4, 27.0, 9.0)
        noise = node_tree.nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = 2.4
        noise.inputs["Detail"].default_value = 2.9
        tones = node_tree.nodes.new("ShaderNodeValToRGB")
        tones.color_ramp.elements[0].color = (0.27, 0.15, 0.067, 1)
        tones.color_ramp.elements[1].color = (0.57, 0.364, 0.159, 1)
        node_tree.links.new(coords.outputs["Object"], stretch.inputs[0])
        node_tree.links.new(stretch.outputs["Vector"], noise.inputs["Vector"])
        node_tree.links.new(noise.outputs["Fac"], tones.inputs[0])
        node_tree.links.new(tones.outputs["Color"], diffuse.inputs["Color"])
    return result


def mesh_object(name, vertices, faces, material_ids, materials):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    for item in materials:
        mesh.materials.append(item)
    for p, material in zip(mesh.polygons, material_ids, strict=True):
        p.material_index = material
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    return obj


def walkway(walk: Walk, mats):
    materials = tuple(
        mats[key] for key in ("deck", walk.edge, "stone", "riser", "band")
    )
    points, faces, ids = [], [], []

    def face(vertices, material):
        start = len(points)
        points.extend(vertices)
        faces.append(tuple(range(start, start + len(vertices))))
        ids.append(material)

    xl, xr = walk.x - WIDTH / 2, walk.x + WIDTH / 2
    profile = walk.course()
    previous = None
    for (y0, z0), (y1, z1) in zip(profile, profile[1:]):
        if y0 == START[-1] and y1 == FINISH[0]:
            previous = None
            continue
        width = (y1 - y0) / STEPS_PER_RUN
        for index in range(STEPS_PER_RUN):
            a, b = y0 + width * index, y0 + width * (index + 1)
            height = z0 + (z1 - z0) * (index / STEPS_PER_RUN)
            face(
                ((xl, a, height), (xr, a, height), (xr, b, height), (xl, b, height)), 0
            )
            for x in (xl, xr):
                side = (
                    (x, a, 0.006),
                    (x, b, 0.006),
                    (x, b, height),
                    (x, a, height),
                )
                edge = (
                    (x, a, height - 0.073),
                    (x, b, height - 0.073),
                    (x, b, height),
                    (x, a, height),
                )
                face(side if x == xr else tuple(reversed(side)), 2)
                # The colored edge extends a few millimeters in front of the stone.
                sign = 1 if x == xr else -1
                edge = tuple((px + sign * 0.003, py, pz) for px, py, pz in edge)
                face(edge if x == xr else tuple(reversed(edge)), 1)
            if previous is not None and previous != height:
                rise = (
                    (xl, a, previous),
                    (xr, a, previous),
                    (xr, a, height),
                    (xl, a, height),
                )
                face(rise, 3)
            previous = height
    mesh_object(
        f"Terraced timber and stone path {walk.edge}", points, faces, ids, materials
    )

    for y, z in profile[1:-1]:
        if START[-1] <= y <= FINISH[0]:
            continue
        # Thin metal-capped landing joints are visible on the top and the near edge.
        cube(
            "Pale landing joint",
            (walk.x, y + JOINT_WIDTH / 2, z - 0.0075),
            (WIDTH + 0.011, JOINT_WIDTH, 0.016),
            mats["band"],
            0.0015,
        )
        for sign in (-1, 1):
            cube(
                "Visible end of landing joint",
                (walk.x + sign * (WIDTH / 2 + 0.004), y + JOINT_WIDTH / 2, z - 0.027),
                (0.008, JOINT_WIDTH, 0.065),
                mats["band"],
                0.0012,
            )
    for x in (xl - 0.005, xr + 0.005):
        cube(
            "Continuous horizontal stone datum",
            (x, -3.98, STONE_Z - 0.003),
            (0.038, 7.14, 0.053),
            mats["sill"],
            0.003,
        )
        cube(
            "Continuous horizontal stone datum",
            (x, 4.05, STONE_Z - 0.003),
            (0.038, 7.2, 0.053),
            mats["sill"],
            0.003,
        )


def word(word, xyz, material, size=0.245, facing_side=False):
    font = bpy.data.curves.new(word, type="FONT")
    font.body = word.upper()
    font.align_x = "CENTER"
    font.align_y = "CENTER"
    font.size = size
    font.materials.append(material)
    obj = bpy.data.objects.new(word, font)
    bpy.context.collection.objects.link(obj)
    obj.location = xyz
    if facing_side:
        obj.rotation_euler = (pi / 2, 0, pi / 2)


def sign(walk, mats):
    y = START_SIGN_Y
    cube(
        "Painted continuation of path edge by start sign",
        (walk.x + WIDTH / 2 - 0.028, -7.62, Z0 + 0.001),
        (0.052, 0.85, 0.002),
        mats[walk.edge],
        0,
    )
    cube(
        f"Path starting nameplate {walk.name}",
        (walk.x, y, Z0 + 0.025),
        (1.07, 0.33, 0.045),
        mats[walk.edge],
        0.011,
    )
    word(walk.name, (walk.x, y, Z0 + 0.049), mats["ink"], size=0.225)


def central_landing(routes, mats):
    cube(
        "Shared level limestone junction",
        (0, 0, Z0 - 0.285),
        (10.62, 0.84, 0.57),
        mats["stone"],
        0.012,
    )
    for x in (-4.0, -2.95, -1.98, -1.01, 0.02, 0.98, 1.93, 2.95, 3.96):
        cube(
            "Limestone course joint",
            (x, 0, Z0 + 0.002),
            (0.015, 0.823, 0.004),
            mats["stone_line"],
            0,
        )
    for route in routes:
        cube(
            "Colored route crossing on the shared landing",
            (route.x + WIDTH / 2 - 0.04, 0, Z0 + 0.007),
            (0.072, 0.835, 0.012),
            mats[route.edge],
            0.002,
        )
    for y in (-0.375, 0.375):
        cube(
            "Pale transverse landing edge",
            (0, y, Z0 + 0.006),
            (10.58, 0.083, 0.010),
            mats["sill"],
            0.002,
        )


def pavilion(mats):
    cube(
        "Level gazebo terrace",
        (0, 8.05, Z0 - 0.29),
        (10.65, 1.62, 0.58),
        mats["stone"],
        0.017,
    )
    cube(
        "Upper gazebo platform",
        (0, 8.6, Z0 - 0.027),
        (2.89, 2.19, 0.052),
        mats["sill"],
        0.015,
    )
    center_y = 8.6
    radius = 1.13
    for i in range(6):
        theta = tau * i / 6 + pi / 6
        x, y = radius * cos(theta), center_y + radius * sin(theta)
        cylinder("Gazebo painted post", (x, y, Z0 + 0.84), 0.046, 1.68, mats["ink"])
    rings = [
        (1.33, Z0 + 1.67),
        (1.34, Z0 + 1.73),
        (0.095, Z0 + 2.31),
    ]
    points = [
        (r * cos(tau * i / 6 + pi / 6), center_y + r * sin(tau * i / 6 + pi / 6), z)
        for r, z in rings
        for i in range(6)
    ]
    faces = [
        (j * 6 + i, j * 6 + (i + 1) % 6, (j + 1) * 6 + (i + 1) % 6, (j + 1) * 6 + i)
        for j in range(2)
        for i in range(6)
    ]
    faces += [tuple(range(12, 18)), tuple(reversed(range(6)))]
    mesh_object(
        "Hexagonal gazebo roof", points, faces, [0] * len(faces), [mats["roof"]]
    )


def garden(mats):
    cube("Garden soil base", (0, 0, -0.065), (21, 25, 0.13), mats["soil"], 0)
    for x in (-5.72, -3.05, 0, 3.05, 5.72):
        cube(
            "Garden planting strip",
            (x, 0, 0.030),
            (1.28, 14.86, 0.063),
            mats["grass"],
            0.012,
        )
    cube(
        "Walk starting forecourt",
        (0, -8.585, Z0 - 0.285),
        (10.60, 1.07, 0.57),
        mats["stone"],
        0.009,
    )
    for x in (-6.3, 6.3):
        cube(
            "Park edge planting bed",
            (x, 0.54, 0.033),
            (0.60, 18.19, 0.072),
            mats["green"],
            0.018,
        )


def camera(eye, look, span, nadir=False):
    bpy.ops.object.camera_add(location=eye)
    obj = bpy.context.object
    if not nadir:
        obj.rotation_euler = (
            (Vector(look) - obj.location).to_track_quat("-Z", "Y").to_euler()
        )
    obj.data.type = "ORTHO"
    obj.data.ortho_scale = span
    return obj


def lamp(xyz, aim, energy, size):
    bpy.ops.object.light_add(type="AREA", location=xyz)
    photo = bpy.context.object
    photo.rotation_euler = (
        (Vector(aim) - photo.location).to_track_quat("-Z", "Y").to_euler()
    )
    photo.data.shape = "DISK"
    photo.data.size = size
    photo.data.energy = energy


def lantern(mats):
    half = 0.5 * (LANTERN_LEVELS[1] - Z0)
    cylinder(
        "Fixed landing lantern stem", (0, 0, Z0 + half), 0.034, 2 * half, mats["bronze"]
    )
    for index, z in enumerate(LANTERN_LEVELS):
        cylinder(
            f"Landmark brass collar {index}", (0, 0, z), 0.052, 0.033, mats["brass"]
        )
    cylinder("Lantern stone plinth", (0, 0, Z0 + 0.029), 0.078, 0.058, mats["sill"])
    cube(
        "Lantern glass body",
        (0, 0, LANTERN_LEVELS[1] + 0.080),
        (0.123, 0.132, 0.132),
        mats["globe"],
        0.017,
    )
    cube(
        "Lantern bronze top",
        (0, 0, LANTERN_LEVELS[1] + 0.156),
        (0.162, 0.179, 0.028),
        mats["bronze"],
        0.013,
    )


def finish_sign(mats):
    y = 7.04
    cube(
        "Gazebo sign post in median",
        (-0.34, y, 0.519),
        (0.078, 0.076, 1.012),
        mats["bronze"],
        0.005,
    )
    cube(
        "Gazebo direction sign",
        (-0.32, y, 1.093),
        (0.065, 0.68, 0.225),
        mats["bronze"],
        0.013,
    )
    word("GAZEBO", (-0.285, y - 0.057, 1.10), mats["ink"], size=0.104, facing_side=True)
    points = [
        (-0.283, y + py, 1.10 + pz)
        for py, pz in (
            (0.201, -0.017),
            (0.255, -0.017),
            (0.255, -0.043),
            (0.312, 0),
            (0.255, 0.042),
            (0.255, 0.017),
            (0.201, 0.017),
        )
    ]
    mesh_object(
        "Arrow to the gazebo terrace", points, [tuple(range(7))], [0], [mats["ink"]]
    )


def landscaping(mats):
    for index, (x, y) in enumerate(
        (
            (-5.80, -5.5),
            (-5.86, -3.55),
            (-5.81, 1.42),
            (-5.80, 5.3),
            (-3.02, -6.08),
            (-3.12, -2.84),
            (-3.04, 1.55),
            (-3.01, 6.13),
            (0.07, -5.89),
            (-0.17, -2.47),
            (0.10, 1.78),
            (0.13, 5.35),
            (3.04, -5.93),
            (3.00, -2.74),
            (3.02, 2.17),
            (3.09, 5.87),
            (5.82, -5.55),
            (5.82, -2.85),
            (5.85, 2.08),
            (5.83, 5.43),
        )
    ):
        for j, (dx, dy) in enumerate(((-0.15, 0.1), (0.15, -0.1), (0.05, 0.24))):
            radius = 0.159 + 0.022 * ((index + j) % 3)
            bpy.ops.mesh.primitive_ico_sphere_add(
                subdivisions=2,
                radius=radius,
                location=(x + dx, y + dy, 0.08 + radius * 0.51),
            )
            shrub = bpy.context.object
            shrub.name = "Clutter low shrub outside the trail"
            shrub.scale = (1.07, 0.99, 0.72)
            shrub.data.materials.append(
                mats[("grass_shade", "fern", "green")[(index + j) % 3]]
            )
        if index % 4 == 2:
            for dx, dy in ((-0.07, 0.08), (0.11, -0.03), (0.07, 0.22)):
                cylinder(
                    "Clutter plant blossom",
                    (x + dx, y + dy, 0.225),
                    0.055,
                    0.014,
                    mats["flowers"],
                )
    for x, y in ((-3.05, -4.88), (3.07, 4.12)):
        cube(
            "Clutter small folded wood garden bench",
            (x, y, 0.385),
            (0.54, 0.75, 0.091),
            mats["deck"],
            0.018,
        )
        for dy in (-0.275, 0.275):
            cube(
                "Clutter wooden garden bench leg",
                (x, y + dy, 0.198),
                (0.32, 0.089, 0.378),
                mats["bronze"],
                0.008,
            )


def scene_frame(preset: RenderPreset, world: str) -> bpy.types.Scene:
    state = g.scene()
    g.configure_render(
        state, preset.width, preset.height, preset.threads, preset.samples
    )
    state.view_settings.exposure = -0.30
    state.world.use_nodes = True
    background = state.world.node_tree.nodes.get("Background")
    background.inputs[0].default_value = (0.52, 0.56, 0.58, 1)
    background.inputs[1].default_value = 0.62
    mats = palette(preset.background_clutter)
    garden(mats)
    routes = walks(world)
    central_landing(routes, mats)
    pavilion(mats)
    lantern(mats)
    finish_sign(mats)
    for walk in routes:
        walkway(walk, mats)
        sign(walk, mats)
    if preset.background_clutter:
        landscaping(mats)
    lamp((3.3, -3.8, 8.2), (0, 0, 0.3), 960, 9)
    lamp((-5.3, 4.1, 9.5), (0, 0, 0.4), 620, 8)
    return state


def configure_capture(
    state: bpy.types.Scene, role: str, width: int
) -> bpy.types.Object:
    eye, target, span, size = CAMERAS[role]
    cam = camera(eye, target, span, role == "plan")
    cam.name = role
    state.render.resolution_x, state.render.resolution_y = [
        round(dimension * width / 1070) for dimension in size
    ]
    return cam


def evaluate(state: bpy.types.Scene) -> Record:
    bpy.context.view_layer.update()
    geometry = {}
    for obj in state.objects:
        if obj.type != "MESH" or not obj.name.startswith(
            (
                "Terraced timber",
                "Shared level limestone",
                "Level gazebo terrace",
                "Walk starting forecourt",
                "Landmark brass collar",
                "Clutter ",
            )
        ):
            continue
        bound = [obj.matrix_world @ Vector(v) for v in obj.bound_box]
        result = {
            "bounds_um": [
                [round(edge(p[axis] for p in bound) * 1_000_000) for edge in (min, max)]
                for axis in range(3)
            ]
        }
        if obj.name.startswith("Terraced timber"):
            steps = []
            for poly in obj.data.polygons:
                if poly.material_index != 0:
                    continue
                world_top = [
                    obj.matrix_world @ obj.data.vertices[index].co
                    for index in poly.vertices
                ]
                steps.append(
                    [
                        round(min(p.y for p in world_top) * 1_000_000),
                        round(max(p.y for p in world_top) * 1_000_000),
                        round(min(p.z for p in world_top) * 1_000_000),
                        round(max(p.z for p in world_top) * 1_000_000),
                    ]
                )
            result["treads_um"] = steps
        geometry[obj.name] = result
    return geometry


def session(
    layout_record: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    active = None
    state = None
    recorded = {}

    def prepare(capture: Capture) -> bpy.types.Scene:
        nonlocal active, state
        world = CAPTURE_WORLDS[capture.variant]
        if world != active:
            active = world
            state = scene_frame(preset, world)
            recorded[capture.variant] = evaluate(state)
        configure_capture(state, capture.view.name, preset.width)
        return state

    def finish(output: Path, captures: list[RenderedCapture]) -> Record:
        return {
            "case_worlds": CAPTURE_WORLDS,
            "authored_layout": layout_record,
            "evaluated_geometry": recorded,
            "captures": [
                {
                    "variant": row.capture.variant,
                    "view": row.capture.view.id,
                    "private": row.capture.private,
                    "path": row.capture.relative_path.as_posix(),
                    "sha256": row.sha256,
                }
                for row in captures
            ],
        }

    return CaptureSession(prepare, finish_pool=finish)


def main() -> None:
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("dest", type=Path)
    parser.add_argument("--world", choices=WORLDS, default="base")
    parser.add_argument("--views", nargs="+", choices=VIEWS, default=VIEWS)
    parser.add_argument("--samples", type=int, default=13)
    parser.add_argument("--threads", type=int, default=4)
    parser.add_argument("--dressed", action="store_true")
    args = parser.parse_args()
    preset = RenderPreset(1070, 1300, args.samples, args.threads, args.dressed)
    state = scene_frame(preset, args.world)
    for role in args.views:
        cam = configure_capture(state, role, preset.width)
        g.render(state, cam, args.dest / f"{role}.png")


if __name__ == "__main__":
    main()
