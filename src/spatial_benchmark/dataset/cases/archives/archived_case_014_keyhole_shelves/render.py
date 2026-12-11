"""CPU RGB prototype for the paired keyhole shelves."""

from argparse import ArgumentParser
from math import cos, pi, sin, tau
from pathlib import Path

import bpy
from mathutils import Vector

from spatial_benchmark.blender import geometry as g
from spatial_benchmark.blender.objects import cube
from spatial_benchmark.dataset.authoring.spec import (
    Capture,
    CaptureSession,
    Record,
    RenderedCapture,
    RenderRequest,
)
from spatial_benchmark.dataset.case import RenderPreset

from .layout import (
    BRACKET_DROP,
    CAMERAS,
    CAPTURE_WORLDS,
    HEAD_RADIUS,
    HOLE_RADIUS,
    INNER,
    LABELS,
    OPTIONS,
    RIVET_OFFSET,
    SCREW_X,
    SHANK_RADIUS,
    SHELF_DEPTH,
    SHELF_WIDTH,
    SIDE_STOP,
    SLOT_HALF_HEIGHT,
    TAIL,
    VIEWS,
    WORLDS,
    Shelf,
    layout,
)


COLORS = {
    "plaster": (0.23, 0.252, 0.240),
    "joint": (0.15, 0.173, 0.159),
    "timber": (0.43, 0.31, 0.19),
    "facet": (0.34, 0.215, 0.115),
    "plate": (0.45, 0.49, 0.49),
    "head": (0.58, 0.59, 0.56),
    "fastener": (0.14, 0.15, 0.13),
    "slot_inner": (0.080, 0.087, 0.079),
    "blue": (0.13, 0.259, 0.293),
    "amber": (0.50, 0.307, 0.095),
    "label": (0.73, 0.71, 0.56),
    "ink": (0.012, 0.015, 0.011),
    "floor": (0.24, 0.224, 0.187),
    "brass": (0.38, 0.246, 0.090),
    "porcelain": (0.68, 0.59, 0.418),
    "glaze": (0.090, 0.23, 0.24),
    "stoneware": (0.32, 0.20, 0.14),
    "linen": (0.51, 0.45, 0.34),
    "packing": (0.47, 0.38, 0.215),
}

BRACKET_Y = -0.018
FRONT = -SHELF_DEPTH
PLATE_WIDTH = 0.514
PLATE_HEIGHT = 0.157
PLATE_DEPTH = 0.006
LABEL_HALF_WIDTH = 0.074


def materials(dressed: bool) -> dict:
    result = {
        name: g.material(name, value, shader="diffuse")
        for name, value in COLORS.items()
    }
    if dressed:
        for name in ("timber", "facet"):
            grain = result[name].node_tree
            diffuse = grain.nodes.get("Diffuse BSDF")
            coordinate = grain.nodes.new("ShaderNodeTexCoord")
            stretch = grain.nodes.new("ShaderNodeVectorMath")
            stretch.operation = "MULTIPLY"
            stretch.inputs[1].default_value = (1.7, 28.0, 30.0)
            noise = grain.nodes.new("ShaderNodeTexNoise")
            noise.inputs["Scale"].default_value = 3.2
            noise.inputs["Detail"].default_value = 2.8
            colors = grain.nodes.new("ShaderNodeValToRGB")
            colors.color_ramp.elements[0].color = (0.27, 0.146, 0.052, 1)
            colors.color_ramp.elements[1].color = (0.47, 0.29, 0.14, 1)
            grain.links.new(coordinate.outputs["Object"], stretch.inputs[0])
            grain.links.new(stretch.outputs["Vector"], noise.inputs["Vector"])
            grain.links.new(noise.outputs["Fac"], colors.inputs[0])
            grain.links.new(colors.outputs["Color"], diffuse.inputs["Color"])
    return result


def front_cylinder(name, x, y, z, radius, depth, surface, vertices=80):
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=vertices,
        radius=radius,
        depth=depth,
        location=(x, y, z),
        rotation=(pi / 2, 0, 0),
    )
    item = bpy.context.object
    item.name = name
    item.data.materials.append(surface)
    return item


def cut(plate, cutter):
    modifier = plate.modifiers.new("Through slot", "BOOLEAN")
    modifier.operation = "DIFFERENCE"
    modifier.solver = "EXACT"
    modifier.object = cutter
    bpy.context.view_layer.objects.active = plate
    bpy.ops.object.modifier_apply(modifier=modifier.name)
    bpy.data.objects.remove(cutter, do_unlink=True)


def bracket(level, side, travel, shift, mats):
    x = side * SCREW_X
    z = level - BRACKET_DROP
    anchor = x + shift
    x_hole = anchor - travel
    center = anchor + 0.014
    tag = f"{round(level * 1000)} {side:+d}"
    plate = cube(
        f"Mounted through-slotted steel bracket {tag}",
        (center, BRACKET_Y, z),
        (PLATE_WIDTH, PLATE_DEPTH, PLATE_HEIGHT),
        mats["plate"],
        0,
    )
    lip = x_hole
    back = anchor + (TAIL if travel > 0 else -TAIL)
    track = cube(
        "Temporary narrow through-slot cutter",
        ((lip + back) / 2, BRACKET_Y, z),
        (abs(lip - back), 0.05, 2 * SLOT_HALF_HEIGHT),
        mats["plate"],
        0,
    )
    opening = front_cylinder(
        "Temporary round through-opening cutter",
        x_hole,
        BRACKET_Y,
        z,
        HOLE_RADIUS,
        0.05,
        mats["plate"],
    )
    cut(plate, track)
    cut(plate, opening)
    if len(plate.data.vertices) < 40:
        raise RuntimeError("The model mounting plate did not receive the circular cut.")
    cube(
        f"Bracket shoulder to underside {tag}",
        (center, -0.064, level - 0.075),
        (PLATE_WIDTH, 0.11, 0.030),
        mats["plate"],
        0.0015,
    )
    front_cylinder(
        f"Fixed screw shank {tag}", x, -0.012, z, SHANK_RADIUS, 0.050, mats["fastener"]
    )
    front_cylinder(
        f"Large retaining head {tag}", x, -0.038, z, HEAD_RADIUS, 0.014, mats["head"]
    )
    front_cylinder(
        "Hex center of retaining head",
        x,
        -0.046,
        z,
        0.010,
        0.004,
        mats["fastener"],
        vertices=6,
    )
    for u in (-RIVET_OFFSET, RIVET_OFFSET):
        front_cylinder(
            "Bracket assembly rivet",
            center + u,
            -0.023,
            z + 0.054,
            0.006,
            0.003,
            mats["fastener"],
        )


def plaque(shelf, shift, mats):
    z = shelf.top - 0.035
    cube(
        "Shop shelf enamel nameplate",
        (shift, FRONT - 0.013, z),
        (2 * LABEL_HALF_WIDTH, 0.006, 0.036),
        mats["label"],
        0.002,
    )
    curve = bpy.data.curves.new(shelf.name, type="FONT")
    curve.body = shelf.name.upper()
    curve.align_x = "CENTER"
    curve.align_y = "CENTER"
    curve.size = 0.034 if shelf.name == "Walnut" else 0.039
    curve.materials.append(mats["ink"])
    label = bpy.data.objects.new(f"Shop shelf name {shelf.name}", curve)
    bpy.context.collection.objects.link(label)
    label.location = (shift, FRONT - 0.017, z)
    label.rotation_euler.x = pi / 2


def fascia_decor(shelf, shift, mats):
    if shelf.name != "Cedar":
        return
    z = shelf.top - 0.039
    for side in (-1, 1):
        x = side * SCREW_X + shift
        other = x - 0.122
        cube(
            "Fascia shallow brass inlay",
            ((x + other) / 2, FRONT - 0.012, z),
            (abs(other - x), 0.004, 0.017),
            mats["brass"],
            0.001,
        )
        front_cylinder(
            "Decorative flush casing screw",
            x,
            FRONT - 0.016,
            z,
            0.015,
            0.005,
            mats["fastener"],
        )
        front_cylinder(
            "Front finger recess ring",
            other,
            FRONT - 0.016,
            z,
            0.034,
            0.008,
            mats["brass"],
        )
        front_cylinder(
            "Dark bottom of shallow front finger recess",
            other,
            FRONT - 0.0205,
            z,
            0.027,
            0.002,
            mats["slot_inner"],
        )


def draw_shelf(shelf: Shelf, shift: float, mats: dict):
    z = shelf.top
    cube(
        f"Level ceramic display shelf {round(z * 1000)}",
        (shift, -SHELF_DEPTH / 2, z - 0.0315),
        (SHELF_WIDTH, SHELF_DEPTH, 0.063),
        mats["timber"],
        0.003,
    )
    cube(
        "Pottery shelf front fascia",
        (shift, FRONT - 0.001, z - 0.039),
        (SHELF_WIDTH, 0.022, 0.079),
        mats["facet"],
        0.003,
    )
    plaque(shelf, shift, mats)
    fascia_decor(shelf, shift, mats)
    for side, move in zip((-1, 1), shelf.travel, strict=True):
        bracket(z, side, move, shift, mats)


def room(mats):
    cube(
        "Plastered display wall",
        (0, 0.065, 1.44),
        (4.2, 0.13, 2.88),
        mats["plaster"],
        0,
    )
    for z in (0.225, 0.403, 0.795, 1.185, 1.575, 1.965, 2.355, 2.72):
        cube(
            "Surface between plaster panel courses",
            (0, -0.001, z),
            (3.4, 0.003, 0.005),
            mats["joint"],
            0.0005,
        )
    ledge = SHELF_WIDTH / 2 + SIDE_STOP
    for side, color in ((-1, "blue"), (1, "amber")):
        cube(
            f"Fixed signed pilaster and shelf travel stop {side:+d}",
            (side * (ledge + 0.046), -0.173, 1.205),
            (0.092, 0.413, 1.98),
            mats[color],
            0.005,
        )
        cube(
            "Side pilaster painted edge strip",
            (side * (ledge + 0.049), -0.382, 1.205),
            (0.044, 0.010, 1.98),
            mats[color],
            0.001,
        )
    cube("Shop wood floor", (0, -2.0, -0.057), (5.3, 4.2, 0.113), mats["floor"], 0)


def orthographic(eye, aim, scale):
    bpy.ops.object.camera_add(location=eye)
    cam = bpy.context.object
    cam.rotation_euler = (
        (Vector(aim) - cam.location).to_track_quat("-Z", "Y").to_euler()
    )
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = scale
    return cam


def light(xyz, look, energy, span):
    bpy.ops.object.light_add(type="AREA", location=xyz)
    light = bpy.context.object
    light.rotation_euler = (
        (Vector(look) - light.location).to_track_quat("-Z", "Y").to_euler()
    )
    light.data.shape = "DISK"
    light.data.energy = energy
    light.data.size = span


def pottery(name, x, y, z, profile, surface):
    sides = 48
    verts = [
        (x + rad * cos(tau * i / sides), y + rad * sin(tau * i / sides), z + high)
        for rad, high in profile
        for i in range(sides)
    ]
    faces = [
        (
            j * sides + i,
            j * sides + (i + 1) % sides,
            (j + 1) * sides + (i + 1) % sides,
            (j + 1) * sides + i,
        )
        for j in range(len(profile) - 1)
        for i in range(sides)
    ]
    faces.append(tuple(reversed(range(sides))))
    faces.append(tuple(range((len(profile) - 1) * sides, len(profile) * sides)))
    data = bpy.data.meshes.new(name)
    data.from_pydata(verts, [], faces)
    data.update()
    data.materials.append(surface)
    obj = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(obj)
    for polygon in list(data.polygons)[:-2]:
        polygon.use_smooth = True


def dress_shelf(shelf: Shelf, shift: float, row: int, mats: dict) -> None:
    top = shelf.top
    bowl = [
        (0.038, 0),
        (0.044, 0.008),
        (0.064, 0.020),
        (0.085, 0.050),
        (0.084, 0.055),
        (0.077, 0.054),
        (0.056, 0.026),
        (0.032, 0.009),
    ]
    urn = [
        (0.035, 0),
        (0.058, 0.012),
        (0.071, 0.047),
        (0.058, 0.094),
        (0.036, 0.119),
        (0.032, 0.142),
        (0.025, 0.142),
        (0.026, 0.118),
        (0.045, 0.096),
        (0.055, 0.045),
        (0.028, 0.012),
    ]
    platter = [
        (0.054, 0),
        (0.068, 0.005),
        (0.102, 0.013),
        (0.111, 0.022),
        (0.104, 0.025),
        (0.078, 0.016),
        (0.043, 0.009),
    ]
    objects = (
        (
            (-0.53, -0.155, "glaze", bowl),
            (0.38, -0.230, "porcelain", urn),
            (0.56, -0.163, "stoneware", bowl),
        ),
        (
            (-0.53, -0.155, "porcelain", platter),
            (-0.32, -0.225, "stoneware", bowl),
            (0.46, -0.180, "glaze", bowl),
        ),
        (
            (-0.43, -0.210, "stoneware", urn),
            (0.29, -0.139, "glaze", bowl),
            (0.53, -0.221, "porcelain", urn),
        ),
        (
            (-0.46, -0.193, "glaze", bowl),
            (-0.25, -0.150, "porcelain", bowl),
            (0.42, -0.177, "porcelain", platter),
        ),
    )
    for x, y, material, profile in objects[row]:
        pottery(
            f"Clutter displayed ceramic {round(top * 1000)}",
            x + shift,
            y,
            top,
            profile,
            mats[material],
        )
    if row == 3:
        for j in range(3):
            towel = cube(
                f"Clutter folded shop cloth {round(top * 1000)}",
                (0.06 + shift, -0.212, top + 0.006 + 0.009 * j),
                (0.180, 0.129, 0.012),
                mats["linen"],
                0.004,
            )
            towel.rotation_euler.z = -0.14 + j * 0.025


def scene_frame(preset: RenderPreset, world: str, oracle: bool) -> bpy.types.Scene:
    result = g.scene()
    g.configure_render(
        result, preset.width, preset.height, preset.threads, preset.samples
    )
    result.view_settings.exposure = -0.42
    result.world.use_nodes = True
    environment = result.world.node_tree.nodes.get("Background")
    environment.inputs[0].default_value = (0.47, 0.50, 0.52, 1)
    environment.inputs[1].default_value = 0.48
    mats = materials(preset.background_clutter)
    room(mats)
    shelves = layout(world)
    for index, shelf in enumerate(shelves):
        if oracle and shelf.name == OPTIONS[LABELS[world]]:
            start, end = shelf.interval(INNER)
            shift = (start + end) / 2
        else:
            shift = 0.0
        draw_shelf(shelf, shift, mats)
        if preset.background_clutter:
            dress_shelf(shelf, shift, index, mats)
    if preset.background_clutter:
        cube(
            "Clutter folded kraft carton on shop floor",
            (-0.33, -0.36, 0.113),
            (0.49, 0.31, 0.226),
            mats["packing"],
            0.008,
        )
    light((-1.9, -2.1, 2.6), (0, 0, 1.1), 375, 2.1)
    light((1.8, -1.6, 2.1), (0, 0, 1.0), 280, 1.8)
    light((0, -1.8, 0.65), (0, 0, 1.08), 105, 1.25)
    return result


def configure_capture(
    state: bpy.types.Scene, role: str, width: int
) -> bpy.types.Object:
    eye, point, span, size = CAMERAS[role]
    cam = orthographic(eye, point, span)
    cam.name = role
    state.render.resolution_x, state.render.resolution_y = [
        round(dimension * width / 1100) for dimension in size
    ]
    return cam


def evaluated_geometry(state: bpy.types.Scene) -> Record:
    bpy.context.view_layer.update()
    result = {}
    checked = (
        "Mounted through-slotted",
        "Large retaining head",
        "Fixed screw shank",
        "Level ceramic display shelf",
        "Bracket shoulder to underside",
        "Fixed signed pilaster",
        "Clutter ",
    )
    for obj in state.objects:
        if obj.type != "MESH" or not obj.name.startswith(checked):
            continue
        pts = [obj.matrix_world @ Vector(corner) for corner in obj.bound_box]
        result[obj.name] = {
            "bounds_um": [
                [round(1_000_000 * f(p[axis] for p in pts)) for f in (min, max)]
                for axis in range(3)
            ]
        }
        if obj.name.startswith("Mounted through-slotted"):
            result[obj.name]["vertices_um"] = [
                [round(1_000_000 * coord) for coord in obj.matrix_world @ vertex.co]
                for vertex in obj.data.vertices
            ]
    return result


def session(
    layout_record: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    active = None
    scene = None
    observed = {}

    def prepare(capture: Capture) -> bpy.types.Scene:
        nonlocal active, scene
        world = CAPTURE_WORLDS[capture.variant]
        tag = (world, capture.private)
        if active != tag:
            active = tag
            scene = scene_frame(preset, world, capture.private)
            pose = "shifted" if capture.private else "mounted"
            observed.setdefault(capture.variant, {})[pose] = evaluated_geometry(scene)
        configure_capture(scene, capture.view.name, preset.width)
        return scene

    def finish(output: Path, captures: list[RenderedCapture]) -> Record:
        return {
            "case_worlds": CAPTURE_WORLDS,
            "authored_layout": layout_record,
            "evaluated_geometry": observed,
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


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("dest", type=Path)
    parser.add_argument("--world", choices=WORLDS, default="base")
    parser.add_argument("--views", nargs="+", choices=VIEWS, default=VIEWS)
    parser.add_argument("--samples", type=int, default=12)
    parser.add_argument("--threads", type=int, default=4)
    parser.add_argument("--dressed", action="store_true")
    args = parser.parse_args()
    preset = RenderPreset(1100, 894, args.samples, args.threads, args.dressed)
    for role in args.views:
        state = scene_frame(preset, args.world, role == "oracle")
        cam = configure_capture(state, role, preset.width)
        g.render(state, cam, args.dest / f"{role}.png")


if __name__ == "__main__":
    main()
