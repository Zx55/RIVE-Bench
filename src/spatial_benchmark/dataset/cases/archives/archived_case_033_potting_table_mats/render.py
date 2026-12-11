"""CPU RGB prototype for the potting-table mat footprints."""

from argparse import ArgumentParser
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
    FOOT_MARK_HEIGHT,
    FOOT_MARK_INSET,
    LEG_X,
    LEG_Y,
    RADIUS,
    RUG_HEIGHT,
    RUG_THICKNESS,
    SCALE,
    SHOE_TOP,
    SHOE_WIDTH,
    STOOL_RADIUS,
    TABLE_Z,
    VIEWS,
    WORLDS,
    Tray,
    layout,
)

COLORS = {
    "floor": (0.33, 0.32, 0.29),
    "grout": (0.25, 0.25, 0.23),
    "table": (0.47, 0.287, 0.132),
    "edge": (0.32, 0.174, 0.072),
    "foot": (0.135, 0.15, 0.13),
    "cream": (0.78, 0.74, 0.59),
    "charcoal": (0.13, 0.18, 0.20),
    "ochre": (0.55, 0.35, 0.083),
    "clay": (0.50, 0.17, 0.126),
    "green": (0.077, 0.235, 0.146),
    "green_rib": (0.13, 0.29, 0.16),
    "plum": (0.26, 0.087, 0.18),
    "plum_rib": (0.33, 0.137, 0.23),
    "Amber": (0.63, 0.33, 0.050),
    "Teal": (0.035, 0.36, 0.38),
    "Burgundy": (0.37, 0.068, 0.078),
    "Slate": (0.17, 0.23, 0.35),
    "stool": (0.112, 0.20, 0.28),
    "board": (0.58, 0.42, 0.235),
    "clay_pot": (0.47, 0.23, 0.126),
    "potting_soil": (0.085, 0.059, 0.039),
    "leaf": (0.106, 0.21, 0.068),
    "sage": (0.18, 0.31, 0.10),
    "packet": (0.64, 0.55, 0.33),
    "steel": (0.36, 0.40, 0.38),
    "linen": (0.53, 0.55, 0.43),
}


def surface(dressed: bool) -> dict:
    materials = {
        name: g.material(name, rgb, shader="diffuse") for name, rgb in COLORS.items()
    }
    if dressed:
        tree = materials["table"].node_tree
        diffuse = tree.nodes.get("Diffuse BSDF")
        texcoord = tree.nodes.new("ShaderNodeTexCoord")
        stretch = tree.nodes.new("ShaderNodeVectorMath")
        stretch.operation = "MULTIPLY"
        stretch.inputs[1].default_value = (2.0, 34.0, 12.0)
        texture = tree.nodes.new("ShaderNodeTexNoise")
        texture.inputs["Scale"].default_value = 1.8
        texture.inputs["Detail"].default_value = 2.7
        tones = tree.nodes.new("ShaderNodeValToRGB")
        tones.color_ramp.elements[0].color = (0.29, 0.155, 0.073, 1)
        tones.color_ramp.elements[1].color = (0.53, 0.329, 0.169, 1)
        tree.links.new(texcoord.outputs["Object"], stretch.inputs[0])
        tree.links.new(stretch.outputs["Vector"], texture.inputs["Vector"])
        tree.links.new(texture.outputs["Fac"], tones.inputs[0])
        tree.links.new(tones.outputs["Color"], diffuse.inputs["Color"])
    return materials


def loc(x, y, z):
    return (SCALE * x, SCALE * y, z)


def bench(mats):
    cube(
        "Potting table worktop",
        (0, 0, TABLE_Z - 0.028),
        (4.62 * SCALE, 4.60 * SCALE, 0.056),
        mats["table"],
        0.010,
    )
    for x in (-2.21, 2.21):
        cube(
            "Table end apron",
            loc(x, 0, TABLE_Z - 0.099),
            (0.045, 4.53 * SCALE, 0.10),
            mats["edge"],
            0.003,
        )
    for y in (-2.23, 2.23):
        cube(
            "Table side apron",
            loc(0, y, TABLE_Z - 0.099),
            (4.39 * SCALE, 0.050, 0.10),
            mats["edge"],
            0.003,
        )
    for x, colors in ((-LEG_X, ("charcoal", "cream")), (LEG_X, ("ochre", "clay"))):
        for y, color in zip((-LEG_Y, LEG_Y), colors, strict=True):
            cube(
                "Dark table leg",
                loc(x, y, (TABLE_Z - 0.035) / 2 + 0.02),
                (0.083, 0.083, TABLE_Z - 0.035),
                mats["foot"],
                0.004,
            )
            cube(
                f"Indexed leg floor shoe {color}",
                loc(x, y, SHOE_TOP / 2),
                (SHOE_WIDTH, SHOE_WIDTH, SHOE_TOP),
                mats[color],
                0.008,
            )
            cube(
                f"Indexed leg head on worktop {color}",
                loc(x, y, TABLE_Z + 0.004),
                (0.102, 0.102, 0.008),
                mats[color],
                0.006,
            )
            mark_y = SCALE * y - (FOOT_MARK_INSET if y > 0 else -FOOT_MARK_INSET)
            cylinder(
                f"Visible floor-shoe screw {color}",
                (SCALE * x, mark_y, (SHOE_TOP + FOOT_MARK_HEIGHT) / 2),
                0.0072,
                FOOT_MARK_HEIGHT - SHOE_TOP,
                mats["steel"] if color in ("charcoal", "clay") else mats["foot"],
            )


def rug(center, color, z, mats):
    x, y = center
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=160,
        location=loc(x, y, z),
        radius=RADIUS * SCALE,
        depth=RUG_THICKNESS,
    )
    body = bpy.context.object
    body.name = f"{color.title()} round floor mat"
    body.data.materials.append(mats[color])
    ridges = [0.12, 0.29, 0.46, 0.63, 0.80, 0.97, 1.14, 1.225]
    for radius in ridges:
        bpy.ops.mesh.primitive_torus_add(
            major_segments=96,
            minor_segments=8,
            location=loc(x, y, z + 0.0067),
            major_radius=radius * SCALE,
            minor_radius=0.003,
        )
        ring = bpy.context.object
        ring.name = f"{color.title()} molded round tread"
        ring.data.materials.append(mats[f"{color}_rib"])
        for poly in ring.data.polygons:
            poly.use_smooth = True
    cylinder(
        f"{color.title()} small matching center boss",
        loc(x, y, z + 0.007),
        0.030 * SCALE,
        0.0035,
        mats[f"{color}_rib"],
    )


def tray(item: Tray, mats: dict, *, oracle=False) -> None:
    x, y = item.center
    w, h = (2 * half * SCALE for half in item.half)
    z = 0.04 if oracle else TABLE_Z
    color = mats[item.tint]
    cube(f"{item.tint} full tray base", loc(x, y, z + 0.004), (w, h, 0.008), color, 0)
    for sign in (-1, 1):
        cube(
            f"{item.tint} long rim",
            (SCALE * x, SCALE * y + sign * (h / 2 - 0.006), z + 0.028),
            (w - 0.010, 0.012, 0.049),
            color,
            0.003,
        )
        cube(
            f"{item.tint} short rim",
            (SCALE * x + sign * (w / 2 - 0.006), SCALE * y, z + 0.028),
            (0.012, h, 0.049),
            color,
            0.003,
        )


def stool(mats):
    cube(
        "Pale carrier board underneath the stored stool",
        (0, 0, 0.048),
        (1.20 * SCALE, 1.58 * SCALE, 0.035),
        mats["board"],
        0.007,
    )
    for x, y in ((-0.31, -0.30), (0.31, -0.30), (0.31, 0.30), (-0.31, 0.30)):
        cube(
            "Wooden stored stool leg",
            loc(x, y, 0.25),
            (0.060, 0.060, 0.36),
            mats["edge"],
            0.003,
        )
        cube(
            "Visible stool leg bracket",
            loc(x, y, 0.407),
            (0.066, 0.065, 0.042),
            mats["steel"],
            0.004,
        )
    cylinder(
        "Raised circular slate-blue stool seat",
        (0, 0, 0.452),
        STOOL_RADIUS * SCALE,
        0.061,
        mats["stool"],
    )
    cylinder(
        "Upholstered stool seat inset",
        (0, 0, 0.483),
        0.439 * SCALE,
        0.009,
        mats["Slate"],
    )


def patio(mats):
    cube("Paved terrace", (0, 0, -0.062), (12, 10, 0.12), mats["grout"], 0)
    for ix in range(-4, 5):
        for iy in range(-4, 5):
            cube(
                "Large terrace paver",
                (ix * 0.78 + (iy % 2) * 0.39, iy * 0.68, -0.021),
                (0.772, 0.671, 0.041),
                mats["floor"],
                0.002,
            )


def photo(eye, target, ortho, *, nadir=True, floor_plan=False):
    bpy.ops.object.camera_add(location=eye)
    cam = bpy.context.object
    if not nadir:
        cam.rotation_euler = (
            (Vector(target) - cam.location).to_track_quat("-Z", "Y").to_euler()
        )
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = ortho
    cam.data.clip_start = 0.012
    if floor_plan:
        cam.data.type = "PERSP"
        cam.data.sensor_fit = "VERTICAL"
        cam.data.lens = 24 * eye[2] / ortho
    return cam


def light(loc, target, size, energy):
    bpy.ops.object.light_add(type="AREA", location=loc)
    lamp = bpy.context.object
    lamp.rotation_euler = (
        (Vector(target) - lamp.location).to_track_quat("-Z", "Y").to_euler()
    )
    lamp.data.shape = "DISK"
    lamp.data.size = size
    lamp.data.energy = energy


def plant(x, y, z, radius, mats):
    soil_h = radius * 1.35
    bpy.ops.mesh.primitive_cone_add(
        vertices=44,
        radius1=radius * 0.75,
        radius2=radius,
        depth=soil_h,
        location=loc(x, y, z + soil_h / 2),
    )
    vessel = bpy.context.object
    vessel.name = "Clutter clay pot"
    vessel.data.materials.append(mats["clay_pot"])
    cylinder(
        "Clutter potted soil",
        loc(x, y, z + soil_h),
        radius * 0.88,
        0.007,
        mats["potting_soil"],
    )
    for step, (dx, dy, bump) in enumerate(
        (
            (0.02, 0.04, 0.065),
            (-0.045, 0.016, 0.085),
            (0.043, -0.05, 0.06),
            (-0.012, -0.035, 0.10),
            (0.03, 0.02, 0.115),
        )
    ):
        bpy.ops.mesh.primitive_uv_sphere_add(
            segments=16,
            ring_count=8,
            radius=radius * 0.37,
            location=loc(x + dx, y + dy, z + soil_h + bump),
        )
        blade = bpy.context.object
        blade.name = "Clutter painted-leaf succulent"
        blade.scale = (0.60, 1, 1.65)
        blade.rotation_euler.y = dx * 8
        blade.rotation_euler.x = dy * 8
        blade.data.materials.append(mats[("leaf", "sage")[step % 2]])
        for face in blade.data.polygons:
            face.use_smooth = True


def dress(mats):
    for x, y, radius in (
        (-1.42, 0.88, 0.102),
        (-1.52, 0.42, 0.092),
        (1.49, 1.20, 0.108),
    ):
        plant(x, y, TABLE_Z, radius, mats)
    for index, (x, y, rotation) in enumerate(
        (
            (1.32, -0.82, -0.24),
            (1.45, -0.89, 0.13),
            (1.51, -1.05, -0.12),
        )
    ):
        packet = cube(
            "Clutter kraft seed packet",
            loc(x, y, TABLE_Z + 0.007 + 0.0095 * index),
            (0.084, 0.135, 0.009),
            mats["packet"],
            0.002,
        )
        packet.rotation_euler.z = rotation
    handle = cylinder(
        "Clutter trowel wooden handle",
        loc(-1.16, -0.94, TABLE_Z + 0.018),
        0.015,
        0.121,
        mats["edge"],
    )
    handle.rotation_euler.y = 1.57
    blade = cube(
        "Clutter trowel blade",
        loc(-0.966, -0.94, TABLE_Z + 0.009),
        (0.118, 0.076, 0.014),
        mats["steel"],
        0.008,
    )
    blade.rotation_euler.z = 0.02
    for index in range(3):
        fold = cube(
            "Clutter stacked gardening towel",
            loc(1.38 + 0.025 * index, 0.48, TABLE_Z + 0.010 + 0.014 * index),
            (0.231, 0.149, 0.021),
            mats["linen"],
            0.007,
        )
        fold.rotation_euler.z = 0.15 + 0.02 * index
    for x, y in ((-2.43, 1.53), (2.44, -1.40)):
        plant(x, y, 0, 0.103, mats)
    for index in range(3):
        cane = cylinder(
            "Clutter loose plant stakes",
            loc(-2.27 + 0.045 * index, -0.79, 0.014),
            0.008,
            0.265,
            mats["edge"],
        )
        cane.rotation_euler.x = 1.57
        cane.rotation_euler.z = 0.15 + 0.03 * index


def scene_frame(preset: RenderPreset, world: str, private: bool) -> bpy.types.Scene:
    state = g.scene()
    g.configure_render(
        state, preset.width, preset.height, preset.threads, preset.samples
    )
    state.view_settings.exposure = -0.48
    mats = surface(preset.background_clutter)
    state.world.use_nodes = True
    backdrop = state.world.node_tree.nodes.get("Background")
    backdrop.inputs[0].default_value = (0.52, 0.56, 0.59, 1)
    backdrop.inputs[1].default_value = 0.52
    patio(mats)
    green, plum, trays = layout(world)
    if not private:
        bench(mats)
        stool(mats)
        if preset.background_clutter:
            dress(mats)
    rug(green, "green", RUG_HEIGHT["left"], mats)
    rug(plum, "plum", RUG_HEIGHT["right"], mats)
    for item in trays:
        tray(item, mats, oracle=private)
    light((-2.80, -2.6, 3.5), (0, 0, 0), 4.0, 620)
    light((2.4, 2.0, 2.4), (0, 0, 0.45), 3.30, 510)
    light((0, -2.7, 1.25), (0, 0, 0.39), 2.1, 105)
    light((0, 2.8, 1.35), (0, 0, 0.39), 2.0, 90)
    return state


def configure_capture(
    state: bpy.types.Scene, role: str, width: int
) -> bpy.types.Object:
    eye, target, span, size = CAMERAS[role]
    cam = photo(
        eye, target, span, nadir=role != "stool", floor_plan=role in ("left", "right")
    )
    cam.name = role
    state.render.resolution_x, state.render.resolution_y = [
        round(dimension * width / 1100) for dimension in size
    ]
    return cam


def evaluated_geometry(state: bpy.types.Scene) -> Record:
    bpy.context.view_layer.update()
    result = {}
    wanted = (
        "round floor mat",
        "small matching center boss",
        "full tray base",
        "Potting table worktop",
        "Indexed leg floor shoe",
        "Indexed leg head on worktop",
        "Visible floor-shoe screw",
        "carrier board",
        "stool seat",
        "stool leg bracket",
        "stool leg",
        "Clutter ",
    )
    for obj in state.objects:
        if obj.type != "MESH" or not any(text in obj.name for text in wanted):
            continue
        verts = [obj.matrix_world @ Vector(corner) for corner in obj.bound_box]
        ul = [
            [round(1_000_000 * edge(p[i] for p in verts)) for edge in (min, max)]
            for i in range(3)
        ]
        result[obj.name] = {"bounds_um": ul}
        if obj.name.endswith("round floor mat"):
            result[obj.name]["rim_um"] = [
                [round(1_000_000 * c) for c in obj.matrix_world @ point.co]
                for point in obj.data.vertices
                if point.co.z > 0
            ]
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
        tag = world, capture.private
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
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("dest", type=Path)
    parser.add_argument("--world", choices=WORLDS, default="base")
    parser.add_argument("--views", nargs="+", choices=VIEWS, default=VIEWS)
    parser.add_argument("--samples", type=int, default=12)
    parser.add_argument("--threads", type=int, default=4)
    parser.add_argument("--dressed", action="store_true")
    args = parser.parse_args()
    preset = RenderPreset(1100, 1087, args.samples, args.threads, args.dressed)
    for role in args.views:
        state = scene_frame(preset, args.world, role == "oracle")
        cam = configure_capture(state, role, preset.width)
        g.render(state, cam, args.dest / f"{role}.png")


if __name__ == "__main__":
    main()
