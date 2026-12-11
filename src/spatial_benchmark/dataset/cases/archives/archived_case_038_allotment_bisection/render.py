"""CPU RGB views of the allotment beds and the two distant line pins."""

from argparse import ArgumentParser
from math import atan2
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
    EDGE_X,
    INDEX_Y,
    PINS_Y,
    VIEWS,
    WORLDS,
    Bed,
    layout,
)


COLORS = {
    "gravel": (0.306, 0.27, 0.205),
    "grass": (0.18, 0.25, 0.11),
    "soil": (0.22, 0.142, 0.079),
    "stone": (0.54, 0.50, 0.39),
    "stone_b": (0.445, 0.426, 0.35),
    "grout": (0.31, 0.29, 0.23),
    "light_edge": (0.62, 0.59, 0.46),
    "dark_edge": (0.20, 0.247, 0.235),
    "threshold": (0.48, 0.47, 0.40),
    "brass": (0.62, 0.414, 0.112),
    "ink": (0.81, 0.77, 0.64),
    "dark": (0.056, 0.068, 0.052),
    "blue": (0.105, 0.287, 0.369),
    "clay": (0.49, 0.230, 0.128),
    "green": (0.131, 0.307, 0.18),
    "rose": (0.48, 0.180, 0.237),
    "porcelain": (0.74, 0.69, 0.51),
    "tile": (0.56, 0.39, 0.19),
    "cedar": (0.30, 0.19, 0.097),
    "olive": (0.095, 0.224, 0.103),
    "leaf": (0.154, 0.27, 0.109),
    "clay_pot": (0.47, 0.253, 0.144),
}
SOIL_Z = 0.196
RAIL_HEIGHT = 0.207


def palette(dressed: bool) -> dict:
    result = {n: g.material(n, c, shader="diffuse") for n, c in COLORS.items()}
    if dressed:
        for name in ("soil", "blue", "clay", "green", "rose"):
            rgb = COLORS[name]
            tree = result[name].node_tree
            surface = tree.nodes.get("Diffuse BSDF")
            mapping = tree.nodes.new("ShaderNodeTexCoord")
            stretch = tree.nodes.new("ShaderNodeVectorMath")
            stretch.operation = "MULTIPLY"
            stretch.inputs[1].default_value = (
                (21.0, 21.0, 28.0) if name == "soil" else (6.0, 9.0, 27.0)
            )
            noise = tree.nodes.new("ShaderNodeTexNoise")
            noise.inputs["Scale"].default_value = 3.3
            noise.inputs["Detail"].default_value = 3.4
            values = tree.nodes.new("ShaderNodeValToRGB")
            for element, scale in zip(
                values.color_ramp.elements, (0.55, 1.3), strict=True
            ):
                element.color = (*[n * scale for n in rgb], 1.0)
            tree.links.new(mapping.outputs["Object"], stretch.inputs[0])
            tree.links.new(stretch.outputs["Vector"], noise.inputs["Vector"])
            tree.links.new(noise.outputs["Fac"], values.inputs["Fac"])
            tree.links.new(values.outputs["Color"], surface.inputs["Color"])
    return result


def terrain(mats):
    cube(
        "Compact gravel garden floor", (0, 0, -0.055), (12, 16, 0.11), mats["gravel"], 0
    )
    for x in (-3.07, 3.07):
        cube(
            "Grass bed against the allotment boundary",
            (x, 0, 0.012),
            (0.84, 13.35, 0.024),
            mats["grass"],
            0.008,
        )
    for side, x in enumerate(EDGE_X):
        edge = "light_edge" if side == 0 else "dark_edge"
        cube(
            "Fixed long paving edge",
            (x - 0.21 if side == 0 else x + 0.21, 0, 0.072),
            (0.062, 13.4, 0.084),
            mats[edge],
            0.001,
        )
        for row in range(-13, 14):
            y = row * 0.50
            cube(
                "Repeated half-meter walkway paver",
                (x, y, 0.026),
                (0.43, 0.490, 0.052),
                mats["stone_b" if row % 3 == 0 else "stone"],
                0.003,
            )
        for k, y in enumerate(INDEX_Y):
            tint = "clay" if k == 0 else "blue"
            cube(
                "Fixed matching threshold index paver",
                (x, y, 0.057),
                (0.270, 0.295, 0.023),
                mats[tint],
                0.004,
            )
            cube(
                f"Paving index center {side} {k}",
                (x, y, 0.070),
                (0.050, 0.052, 0.006),
                mats["porcelain"],
                0.001,
            )


def cut_mesh(bed: Bed, mats):
    vs = [(x, y, SOIL_Z) for x, y in bed.points]
    mesh = bpy.data.meshes.new(f"{bed.label} bed exact polygon")
    mesh.from_pydata(vs, [], [tuple(range(len(vs)))])
    mesh.materials.append(mats["soil"])
    obj = bpy.data.objects.new(f"Exposed soil inside {bed.label}", mesh)
    bpy.context.collection.objects.link(obj)
    obj.modifiers.new("Raised soil depth", "SOLIDIFY").thickness = 0.19

    tint = mats[bed.tint]
    for a, b in zip(bed.points, bed.points[1:] + bed.points[:1], strict=True):
        (x0, y0), (x1, y1) = a, b
        dx, dy = x1 - x0, y1 - y0
        length = (dx * dx + dy * dy) ** 0.5
        offset = 0.022
        center = (
            (x0 + x1) / 2 + offset * dy / length,
            (y0 + y1) / 2 - offset * dx / length,
            RAIL_HEIGHT / 2,
        )
        rim = cube(
            f"Painted outer bed border {bed.tint}",
            center,
            (length + 0.044, 0.044, RAIL_HEIGHT),
            tint,
            0.002,
        )
        rim.rotation_euler.z = atan2(dy, dx)


def word(name, xyz, surface, size=0.16):
    curve = bpy.data.curves.new(name, type="FONT")
    curve.body = name.upper()
    curve.align_x = "CENTER"
    curve.align_y = "CENTER"
    curve.size = size
    curve.materials.append(surface)
    text = bpy.data.objects.new(name, curve)
    bpy.context.collection.objects.link(text)
    text.location = xyz


def nameplate(bed: Bed, mats):
    ys = [p[1] for p in bed.points]
    y = (min(ys) + max(ys)) / 2
    x = 1.46 if bed.tint != "clay" else 1.47
    cube(
        "Wooden low label stand",
        (x, y, 0.052),
        (0.117, 0.15, 0.109),
        mats["cedar"],
        0.003,
    )
    cube(
        f"Painted allotment nameplate {bed.label}",
        (x, y, 0.123),
        (0.70, 0.28, 0.033),
        mats[bed.tint],
        0.006,
    )
    word(bed.label, (x, y, 0.141), mats["ink"], size=0.158)


def pin_thresholds(pins, mats):
    for i, (x, y) in enumerate(zip(pins, PINS_Y, strict=True)):
        cube(
            "Fixed stone gate threshold",
            (0, y, 0.033),
            (3.61, 0.54, 0.066),
            mats["threshold"],
            0.009,
        )
        for tile_x in (-1.46, -0.94, -0.46, 0, 0.46, 0.94, 1.46):
            cube(
                "Stone threshold masonry joint",
                (tile_x, y, 0.067),
                (0.010, 0.496, 0.004),
                mats["grout"],
                0,
            )
        cylinder("Brass line pin base", (x, y, 0.079), 0.061, 0.026, mats["brass"])
        cylinder(
            f"Dark dimple at the bronze pin center {i}",
            (x, y, 0.094),
            0.017,
            0.009,
            mats["dark"],
        )
        word(
            "North gate" if i else "South gate",
            (0, y + (0.38 if i else -0.38), 0.018),
            mats["ink"],
            size=0.225,
        )


def ornament(mats):
    x, y = -0.156, -1.20
    cylinder(
        "Onions bed circular decorative inset",
        (x, y, SOIL_Z + 0.007),
        0.042,
        0.014,
        mats["porcelain"],
    )
    cylinder(
        "Decorative leaf impression center",
        (x, y, SOIL_Z + 0.016),
        0.023,
        0.003,
        mats["tile"],
    )


def camera(eye, span):
    bpy.ops.object.camera_add(location=eye)
    cam = bpy.context.object
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = span
    return cam


def light(location, aim, energy, size):
    bpy.ops.object.light_add(type="AREA", location=location)
    lamp = bpy.context.object
    lamp.rotation_euler = (
        (Vector(aim) - lamp.location).to_track_quat("-Z", "Y").to_euler()
    )
    lamp.data.shape = "DISK"
    lamp.data.size = size
    lamp.data.energy = energy


def greenery(mats):
    for index, (x, y) in enumerate(
        (
            (-2.53, -4.0),
            (-2.49, -2.71),
            (-2.47, -0.1),
            (-2.54, 2.68),
            (-2.54, 4.38),
            (2.54, -4.42),
            (2.53, -2.42),
            (2.57, 0.4),
            (2.54, 2.68),
            (2.53, 4.53),
            (-0.54, -2.58),
            (-0.61, -0.14),
            (-0.64, 2.37),
        )
    ):
        radius = 0.128 + 0.017 * (index % 3)
        cylinder(
            "Clutter terracotta seedling pot",
            (x, y, 0.089),
            radius,
            0.176,
            mats["clay_pot"],
        )
        cylinder(
            "Clutter soil in a temporary pot",
            (x, y, 0.178),
            radius * 0.9,
            0.013,
            mats["soil"],
        )
        for j, (dx, dy, z) in enumerate(
            (
                (0.055, 0.005, 0.221),
                (-0.048, 0.043, 0.235),
                (0.014, -0.045, 0.255),
                (-0.005, 0.01, 0.294),
            )
        ):
            bpy.ops.mesh.primitive_uv_sphere_add(
                segments=15,
                ring_count=8,
                radius=0.059 + 0.012 * (j % 2),
                location=(x + dx, y + dy, z),
            )
            leaf = bpy.context.object
            leaf.name = "Clutter leafy plant outside bed"
            leaf.scale = (1, 0.64, 1.4)
            leaf.rotation_euler.x = dy * 8
            leaf.rotation_euler.y = dx * 8
            leaf.data.materials.append(mats[("leaf", "olive")[(index + j) % 2]])
            for face in leaf.data.polygons:
                face.use_smooth = True
    for index in range(3):
        cane = cylinder(
            "Clutter loose wooden plant stake",
            (-1.47 + 0.055 * index, 2.51, 0.027),
            0.012,
            0.475,
            mats["cedar"],
        )
        cane.rotation_euler.x = 1.57
        cane.rotation_euler.z = -0.11 + 0.025 * index


def scene_frame(preset: RenderPreset, world: str, oracle: bool) -> bpy.types.Scene:
    scene = g.scene()
    g.configure_render(
        scene, preset.width, preset.height, preset.threads, preset.samples
    )
    scene.view_settings.exposure = -0.38
    scene.world.use_nodes = True
    back = scene.world.node_tree.nodes.get("Background")
    back.inputs[0].default_value = (0.55, 0.59, 0.61, 1)
    back.inputs[1].default_value = 0.58
    mats = palette(preset.background_clutter)
    pins, beds = layout(world)
    terrain(mats)
    for bed in beds:
        cut_mesh(bed, mats)
        nameplate(bed, mats)
    pin_thresholds(pins, mats)
    ornament(mats)
    if preset.background_clutter:
        greenery(mats)
    if oracle:
        x0, x1 = pins
        center = (x0 + x1) / 2
        length = ((x1 - x0) ** 2 + 12**2) ** 0.5
        line = cube(
            "Private straight cut line",
            (center, 0, 0.240),
            (length, 0.018, 0.013),
            mats["ink"],
            0.0005,
        )
        line.rotation_euler.z = atan2(12, x1 - x0)
    light((2.8, -4.20, 8.0), (0, 0, 0), 750, 8.0)
    light((-3.9, 4.20, 7.2), (0, 0, 0), 480, 7.0)
    return scene


def configure_capture(
    state: bpy.types.Scene, role: str, width: int
) -> bpy.types.Object:
    eye, span, size = CAMERAS[role]
    cam = camera(eye, span)
    cam.name = role
    state.render.resolution_x, state.render.resolution_y = [
        round(value * width / 1180) for value in size
    ]
    return cam


def evaluated_geometry(state: bpy.types.Scene) -> Record:
    bpy.context.view_layer.update()
    result = {}
    for obj in state.objects:
        if obj.type != "MESH" or not obj.name.startswith(
            (
                "Exposed soil inside",
                "Dark dimple",
                "Paving index center",
                "Painted allotment nameplate",
                "Clutter ",
                "Onions bed circular decorative inset",
            )
        ):
            continue
        mesh = [obj.matrix_world @ Vector(point) for point in obj.bound_box]
        data = {
            "bounds_um": [
                [round(1_000_000 * fn(p[axis] for p in mesh)) for fn in (min, max)]
                for axis in range(3)
            ]
        }
        if obj.name.startswith("Exposed soil inside"):
            data["polygon_um"] = [
                [round(1_000_000 * value) for value in obj.matrix_world @ v.co]
                for v in obj.data.vertices
            ]
        result[obj.name] = data
    return result


def session(
    layout_record: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    active = None
    state = None
    recorded = {}

    def prepare(capture: Capture) -> bpy.types.Scene:
        nonlocal active, state
        world = CAPTURE_WORLDS[capture.variant]
        tag = (world, capture.private)
        if tag != active:
            active = tag
            state = scene_frame(preset, world, capture.private)
            if not capture.private:
                recorded[capture.variant] = evaluated_geometry(state)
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
    p = ArgumentParser(description=__doc__)
    p.add_argument("output", type=Path)
    p.add_argument("--world", choices=WORLDS, default="base")
    p.add_argument("--views", nargs="+", choices=VIEWS, default=VIEWS)
    p.add_argument("--threads", type=int, default=4)
    p.add_argument("--samples", type=int, default=13)
    p.add_argument("--dressed", action="store_true")
    a = p.parse_args()
    preset = RenderPreset(1180, 1430, a.samples, a.threads, a.dressed)
    for role in a.views:
        scene = scene_frame(preset, a.world, role == "oracle")
        cam = configure_capture(scene, role, preset.width)
        g.render(scene, cam, a.output / f"{role}.png")


if __name__ == "__main__":
    main()
