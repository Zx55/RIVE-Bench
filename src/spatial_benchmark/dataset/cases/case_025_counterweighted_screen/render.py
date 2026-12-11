"""Blender assembly, evaluated source marks, and omission captures."""

from math import cos, pi, sin
from pathlib import Path
from typing import Self

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

from spatial_benchmark.blender import geometry as g
from spatial_benchmark.blender.objects import area, cube
from spatial_benchmark.dataset.authoring.spec import (
    Capture,
    CaptureSession,
    Record,
    RenderedCapture,
    RenderRequest,
)
from spatial_benchmark.dataset.case import Point, RenderPreset
from spatial_benchmark.dataset.cases.case_025_counterweighted_screen.layout import (
    LAYOUT,
    OPTIONS,
    ORACLE,
    SOURCES,
    UNIT,
    State,
    camera,
    capture_id,
    keepers,
    verdict,
    verified_state,
    zmetric,
)
from spatial_benchmark.dataset.packets.originals import VARIANTS

Obj = bpy.types.Object
Scene = bpy.types.Scene
Material = bpy.types.Material
RGB = tuple[float, float, float]
ROPE_RADIUS = 3.1
DETENT_Z = 1240
BRACKET_Z = 220
STRIP = LAYOUT["cage_datum"]["x"]
ANCHOR_X, ANCHOR_Z = LAYOUT["cord"]["return_clamp"]
PULLEY_X, PULLEY_Z = LAYOUT["cord"]["fixed_pulley"]
RADIUS = LAYOUT["cord"]["pulley_radius"]
PLATE = LAYOUT["plate"]
BANK = LAYOUT["bank"]


def world(point: Point) -> Point:
    x, y, z = point
    return x * UNIT, y * UNIT, zmetric(z)


def block(
    name: str, low: Point, high: Point, material: Material, bevel: float = 2
) -> Obj:
    center = world(tuple((a + b) / 2 for a, b in zip(low, high, strict=True)))
    size = tuple((b - a) * UNIT for a, b in zip(low, high, strict=True))
    return cube(name, center, size, material, bevel * UNIT)


def cylinder(
    name: str,
    point: Point,
    radius: float,
    depth: float,
    material: Material,
    vertices: int = 48,
) -> Obj:
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=vertices,
        radius=radius * UNIT,
        depth=depth * UNIT,
        location=world(point),
        rotation=(pi / 2, 0, 0),
    )
    obj = bpy.context.object
    obj.name = name
    obj.data.materials.append(material)
    return obj


def drill(
    panel: Obj, holes: list[tuple[float, float, float]], y: float, material: Material
) -> None:
    for x, z, radius in holes:
        bit = cylinder("cutter", (x, y, z), radius, 110, material)
        modifier = panel.modifiers.new("Drilled opening", "BOOLEAN")
        modifier.object = bit
        modifier.operation = "DIFFERENCE"
        bpy.context.view_layer.objects.active = panel
        bpy.ops.object.modifier_apply(modifier=modifier.name)
        bpy.data.objects.remove(bit, do_unlink=True)

    bpy.context.view_layer.objects.active = panel
    bevel = panel.modifiers.new("Machined rim", "BEVEL")
    bevel.width, bevel.segments = 0.0009, 2
    panel.modifiers.new("Weighted normals", "WEIGHTED_NORMAL")


def direct_only(objects: list[Obj]) -> None:
    for obj in objects:
        obj.visible_shadow = False
        obj.visible_diffuse = False
        obj.visible_glossy = False
        obj.visible_transmission = False
        obj.visible_volume_scatter = False


def tube(name: str, points: list[Point], material: Material) -> Obj:
    curve = bpy.data.curves.new(name, "CURVE")
    curve.dimensions = "3D"
    curve.resolution_u = 1
    curve.bevel_resolution = 4
    curve.bevel_depth = ROPE_RADIUS * UNIT
    path = curve.splines.new("POLY")
    path.points.add(len(points) - 1)
    obj = bpy.data.objects.new(name, curve)
    bpy.context.scene.collection.objects.link(obj)
    curve.materials.append(material)
    update_tube(obj, points)
    return obj


def update_tube(obj: Obj, points: list[Point]) -> None:
    for handle, point in zip(obj.data.splines[0].points, points, strict=True):
        handle.co = (*world(point), 1)


def arc(x: float, start: float, end: float) -> list[Point]:
    return [
        (x + RADIUS * cos(angle), 0, PULLEY_Z + RADIUS * sin(angle))
        for angle in (start + (end - start) * index / 32 for index in range(33))
    ]


def surface(name: str, color: RGB, roughness: float, dressed: bool) -> Material:
    material = bpy.data.materials.new(name)
    material.use_nodes = True
    tree = material.node_tree
    shader = tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = (*color, 1)
    shader.inputs["Roughness"].default_value = roughness
    shader.inputs["Metallic"].default_value = 0.22 if roughness < 0.55 else 0.0
    if not dressed:
        return material

    noise = tree.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 132
    noise.inputs["Detail"].default_value = 3
    coordinates = tree.nodes.new("ShaderNodeTexCoord")
    tree.links.new(coordinates.outputs["Object"], noise.inputs["Vector"])
    ramp = tree.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (*(c * 0.61 for c in color), 1)
    ramp.color_ramp.elements[1].color = (*(min(1, c * 1.31) for c in color), 1)
    tree.links.new(noise.outputs["Fac"], ramp.inputs[0])
    tree.links.new(ramp.outputs["Color"], shader.inputs["Base Color"])
    bump = tree.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.19
    bump.inputs["Distance"].default_value = 0.0014
    tree.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    tree.links.new(bump.outputs[0], shader.inputs["Normal"])
    return material


def bolt(name: str, x: int, y: int, z: int, material: Material) -> Obj:
    return cylinder(name, (x, y, z), 6.6, 7, material, vertices=6)


def room(materials: dict[str, Material], dressed: bool, clutter: bool) -> None:
    m = materials
    block("Painted workshop wall", (-1600, 150, -400), (1700, 186, 1880), m["wall"])
    block("Concrete slab", (-1600, -850, -440), (1700, 170, -400), m["concrete"])
    block("Frame plinth", (-610, -16, -391), (1260, 150, -341), m["frame"])
    if not dressed:
        return

    for x in (-735, 210, 1327):
        block("Wall expansion joint", (x, 148, -395), (x + 3, 151, 1880), m["dark"], 0)
    block("Fixed screen pocket", (350, 65, -387), (1235, 105, 986), m["screen"], 4)
    for x in range(367, 1240, 48):
        block(
            "Screen pocket corrugation",
            (x, 60, -382),
            (x + 3, 67, 981),
            m["frame"],
            0.8,
        )
    block("Screen pocket header", (345, 42, 921), (1248, 121, 982), m["frame"])
    if not clutter:
        return

    block("Plywood tool shelf", (-1015, 26, 484), (-489, 144, 508), m["plywood"], 4)
    block("Shelf angle", (-637, 112, 365), (-607, 150, 491), m["iron"], 3)
    block("Oiled block on shelf", (-639, 59, 509), (-524, 120, 547), m["plywood"], 3)
    block("Stowed brush handle", (-625, 62, 548), (-466, 86, 565), m["wood"], 5)
    block("Stowed brush bristles", (-654, 61, 547), (-595, 91, 573), m["dark"], 6)
    block(
        "Parts tin on high shelf", (-432, 110, 1540), (-368, 148, 1635), m["screen"], 7
    )
    block("High shelf", (-764, 94, 1526), (-368, 150, 1539), m["plywood"], 3)


def frame(materials: dict[str, Material]) -> None:
    m = materials
    block(
        "Fixed pulley frame backing", (-362, 25, 1376), (1249, 113, 1740), m["frame"], 4
    )
    block("Corner mount web", (-217, 12, 1440), (-100, 47, 1706), m["steel"])
    block(
        "Fixed pulley collar",
        (PULLEY_X - 64, 4, 1539),
        (PULLEY_X + 56, 25, 1658),
        m["iron"],
    )
    cylinder(
        "Corner pulley wheel", (PULLEY_X, 0, PULLEY_Z), RADIUS - 1.0, 28, m["iron"]
    )
    cylinder(
        "Corner pulley front flange",
        (PULLEY_X, -16, PULLEY_Z),
        RADIUS - 2.5,
        7,
        m["rim"],
    )
    bolt("Fixed pulley axle", PULLEY_X, -23, PULLEY_Z, m["steel"])
    block("Vertical cord entry guide", (-207, -13, 1359), (-141, 32, 1424), m["frame"])
    block(
        "Fixed return bracket",
        (ANCHOR_X - 42, -6, ANCHOR_Z - 55),
        (ANCHOR_X + 42, 41, ANCHOR_Z + 52),
        m["steel"],
    )
    block(
        "Cord clamp jaw",
        (ANCHOR_X - 24, -14, ANCHOR_Z - 14),
        (ANCHOR_X + 11, 7, ANCHOR_Z + 17),
        m["rim"],
    )
    bolt("Clamp load-side bolt", ANCHOR_X - 5, -17, ANCHOR_Z, m["steel"])
    bolt("Clamp upper bracket bolt", ANCHOR_X + 20, -10, ANCHOR_Z + 34, m["iron"])
    bolt("Clamp lower bracket bolt", ANCHOR_X - 18, -10, ANCHOR_Z - 35, m["iron"])
    block("Rail backplate", (338, -48, 1017), (1255, 78, 1474), m["frame"], 4)
    block(
        "Guarded upper track channel",
        (340, -62, 1330),
        (1256, -25, 1495),
        m["frame"],
        4,
    )
    block("Lower channel", (341, -60, 1116), (1256, -44, 1209), m["steel"])
    detents = block(
        "Perforated horizontal rail", (344, -70, 1209), (1252, -45, 1272), m["rim"], 0
    )
    drill(
        detents,
        [(x, DETENT_Z, 9) for x in LAYOUT["cord"]["rail_detents"]],
        -57,
        m["dark"],
    )
    block("Rail bore backing", (341, -42, 1208), (1254, -20, 1273), m["dark"])
    block("Horizontal orange index", (442, -61, 1055), (505, -48, 1104), m["index"], 4)
    for x, z in ((459, 1070), (486, 1090), (755, 1151), (1167, 1151), (1201, 1069)):
        bolt("Rail registration fastener", x, -65, z, m["steel"])


def cage(materials: dict[str, Material]) -> None:
    m = materials
    lo, hi = LAYOUT["cage_datum"]["peephole_span"]
    block("Cage rear", (-470, 30, -389), (73, 66, 1550), m["dark"])
    for x0, x1 in ((-405, -318), (-104, 14)):
        block("Full-height cage edge", (x0, -60, -389), (x1, 59, 1548), m["frame"], 4)
    for a, b in ((-385, lo), (hi, hi + 45), (1266, 1548)):
        block("Cage facing", (-320, -50, a), (-101, -12, b), m["frame"], 2)
    for x0, x1 in ((-320, -301), (-121, -102)):
        block("Cage guide strip", (x0, -4, -361), (x1, 18, 1270), m["rim"])
    block("Narrow cord guard", (-191, -39, hi), (-143, -22, 1270), m["dark"])
    strip = block(
        "Perforated vertical datum", (-107, -75, -369), (-43, -58, 1490), m["rim"], 0
    )
    drill(strip, [(STRIP, z, 7.6) for z in range(-300, 1500, 100)], -66, m["dark"])
    block("Vertical datum index", (-29, -74, 203), (36, -60, 267), m["index"], 4)
    for x, z in LAYOUT["cage_datum"]["index_bolts"]:
        bolt("Guide registration fastener", x, -77, z, m["steel"])
    for z in (-332, 462, 967, 1344):
        bolt("Cage edge fastener", -371, -64, z, m["steel"])


class Bank:
    def __init__(self: Self, variant: str, m: dict[str, Material]) -> None:
        base = verified_state()
        self.panel = block(
            "Keeper cartridge", (-305, -74, 346), (-121, -58, 1054), m["steel"], 0
        )
        positions = keepers(variant, base)
        drill(
            self.panel,
            [(PLATE["x"], z, BANK["hole_radius"]) for z in positions.values()],
            -66,
            m["dark"],
        )
        self.parts = [self.panel]
        for letter, z in positions.items():
            rim = cylinder(
                f"{OPTIONS[letter]} keeper rim",
                (PLATE["x"], -76, z),
                24,
                8,
                m[OPTIONS[letter]],
            )
            drill(rim, [(PLATE["x"], z, BANK["hole_radius"])], -76, m["dark"])
            self.parts.append(rim)
        self.parts.extend(
            bolt("Keeper cartridge fastener", x, -78, z, m["iron"])
            for x, z in ((-279, 369), (-149, 369), (-279, 1031), (-149, 1031))
        )
        self.origin = [obj.location.z for obj in self.parts]
        direct_only(self.parts)

    def place(self: Self, shift: int, on: bool) -> None:
        for obj, z in zip(self.parts, self.origin, strict=True):
            obj.location.z = z + shift * UNIT
            obj.hide_render = not on
            obj.hide_set(not on)


class Moving:
    def __init__(self: Self, m: dict[str, Material]) -> None:
        self.shuttle = [
            block(
                "Yellow carriage", (-57, -112, 1291), (57, -65, 1451), m["yellow"], 8
            ),
            block(
                "Yellow carriage recessed handle base",
                (-42, -125, 1334),
                (42, -109, 1415),
                m["dark"],
                6,
            ),
            block(
                "Yellow carriage handle",
                (-25, -149, 1335),
                (25, -121, 1420),
                m["yellow"],
                8,
            ),
            block(
                "Detent vertical bracket",
                (-13, -106, 1235),
                (13, -87, 1315),
                m["steel"],
                4,
            ),
            cylinder("Transverse indexing pin", (0, -96, DETENT_Z), 11.0, 54, m["rim"]),
            cylinder(
                "Indexing pin handle cap", (0, -125, DETENT_Z), 13.0, 7, m["steel"]
            ),
            bolt("Carriage left cap bolt", -40, -116, 1315, m["steel"]),
            bolt("Carriage right cap bolt", 40, -116, 1315, m["steel"]),
            block(
                "Upper yellow carriage arm",
                (-25, 13, 1428),
                (25, 24, PULLEY_Z + 48),
                m["yellow"],
                5,
            ),
        ]
        self.sheave = [
            cylinder("Moving sheave", (0, 0, PULLEY_Z), RADIUS - 1.0, 25, m["iron"]),
            cylinder(
                "Moving sheave front flange",
                (0, -15, PULLEY_Z),
                RADIUS - 4,
                7,
                m["rim"],
            ),
            bolt("Moving sheave axle", 0, -22, PULLEY_Z, m["steel"]),
        ]
        self.terminal = block(
            "Slide cord terminal",
            (-2, -13, PULLEY_Z + RADIUS - 8),
            (18, 15, PULLEY_Z + RADIUS + 8),
            m["steel"],
            3,
        )
        self.shuttle.extend([*self.sheave, self.terminal])
        self.shuttle_origin = [obj.location.x for obj in self.shuttle]
        center = PLATE["x"]
        w, h = PLATE["half_width"], PLATE["half_height"]
        eye = PLATE["eye_above_center"]
        lug, lug_width = PLATE["eye_x"], PLATE["lug_half_width"]
        self.plate = [
            block(
                "Sliding counterweight plate",
                (center - w, -9, -h),
                (center + w, 9, h),
                m["steel"],
                2,
            ),
            block(
                "Dark inner face of sliding plate",
                (center - w + 14, -11, -h + 14),
                (center + w - 14, -8, h - 14),
                m["plate"],
                2,
            ),
            block(
                "Off-axis lifting lug",
                (lug - lug_width, -10, h - 13),
                (lug + lug_width, 8, eye + 10),
                m["steel"],
                3,
            ),
            cylinder("Lifting eye", (lug, -10, eye), 11, 8, m["steel"]),
            cylinder("Lifting eye center", (lug, -15, eye), 4, 3, m["dark"]),
            bolt("Plate face bolt left", center - 61, -13, 10, m["iron"]),
            bolt("Plate face bolt right", center + 61, -13, 10, m["iron"]),
        ]
        self.plate_origin = [obj.location.z for obj in self.plate]
        self.upper = tube(
            "Working upper cord span",
            [(PULLEY_X, 0, PULLEY_Z + RADIUS), (600, 0, PULLEY_Z + RADIUS)],
            m["cord"],
        )
        self.lower = tube(
            "Working lower return span",
            [(ANCHOR_X - 8, 0, ANCHOR_Z), (600, 0, ANCHOR_Z)],
            m["cord"],
        )
        self.drop = tube(
            "Working vertical cord drop",
            [(PULLEY_X - RADIUS, 0, PULLEY_Z), (PLATE["eye_x"], 0, eye)],
            m["cord"],
        )
        self.turn = tube("Slide cord turn", arc(600, -pi / 2, pi / 2), m["cord"])
        self.corner = tube("Corner cord turn", arc(PULLEY_X, pi / 2, pi), m["cord"])
        direct_only(
            self.shuttle
            + self.plate
            + [self.upper, self.lower, self.drop, self.turn, self.corner]
        )

    def place(self: Self, state: State, original: int) -> None:
        final = original in (5, ORACLE)
        x = state.slide_stop if final else state.slide_start
        if original == 1:
            x = LAYOUT["cord"]["service_slide"]
        center = state.plate_at(x)
        for obj, previous in zip(self.shuttle, self.shuttle_origin, strict=True):
            obj.location.x = previous + x * UNIT
        for obj, previous in zip(self.plate, self.plate_origin, strict=True):
            obj.location.z = previous + center * UNIT
        update_tube(
            self.upper, [(PULLEY_X, 0, PULLEY_Z + RADIUS), (x, 0, PULLEY_Z + RADIUS)]
        )
        update_tube(self.lower, [(ANCHOR_X - 8, 0, ANCHOR_Z), (x, 0, ANCHOR_Z)])
        update_tube(
            self.drop,
            [
                (PULLEY_X - RADIUS, 0, PULLEY_Z),
                (PLATE["eye_x"], 0, center + PLATE["eye_above_center"]),
            ],
        )
        update_tube(self.turn, arc(x, -pi / 2, pi / 2))
        for obj in (self.lower, self.turn, *self.sheave):
            obj.hide_render = state.runs == 1
            obj.hide_set(state.runs == 1)
        self.terminal.hide_render = state.runs == 2
        self.terminal.hide_set(state.runs == 2)


def pixel(scene: Scene, camera_obj: Obj, point: Point) -> list[float]:
    uv = world_to_camera_view(scene, camera_obj, Vector(world(point)))
    return [
        round(uv.x * scene.render.resolution_x, 3),
        round((1 - uv.y) * scene.render.resolution_y, 3),
    ]


def ray_hit(scene: Scene, camera_obj: Obj, point: Point) -> str:
    direction = Vector(world(point)) - camera_obj.location
    depsgraph = bpy.context.evaluated_depsgraph_get()
    hit, _, _, _, obj, _ = scene.ray_cast(
        depsgraph, camera_obj.location, direction.normalized()
    )
    return obj.name if hit else ""


def inspect(scene: Scene, camera_obj: Obj, capture: Capture) -> Record:
    control, original = capture_id(capture.view.id)
    state = verified_state(control)
    record: Record = {
        "control": control,
        "original_view": original,
        "image_size": [scene.render.resolution_x, scene.render.resolution_y],
    }
    marks: dict[str, Point] = {}
    if original == 1:
        x = LAYOUT["cord"]["service_slide"]
        marks = {
            "upper_span": (310, 0, PULLEY_Z + RADIUS),
            "return_span": (310, 0, ANCHOR_Z),
            "clamp_entry": (ANCHOR_X + 48, 0, ANCHOR_Z),
            "upper_tangent": (x - 20, 0, PULLEY_Z + RADIUS),
            "return_tangent": (x - 20, 0, ANCHOR_Z),
            "corner_axle": (PULLEY_X, -27, PULLEY_Z),
            "clamp": (ANCHOR_X - 4, -20, ANCHOR_Z),
            **{
                f"bend_{index}": (
                    x + 1.03 * (px - x),
                    y,
                    PULLEY_Z + 1.03 * (z - PULLEY_Z),
                )
                for index, (px, y, z) in enumerate(arc(x, -pi / 2, pi / 2)[2:32:7])
            },
            "sheave_axle": (x, -26, PULLEY_Z),
            "slide_terminal": (x + 8, -13, PULLEY_Z + RADIUS),
        }
        record["rail_pixel"] = pixel(scene, camera_obj, (x, -125, DETENT_Z))[1]
        record["route_ray_hits"] = {
            key: ray_hit(scene, camera_obj, point) for key, point in marks.items()
        }

    elif original in (2, 5):
        x = state.slide_start if original == 2 else state.slide_stop
        marks = {"pin": (x, -130, DETENT_Z), "index_bolt": (459, -69, 1070)}
        marks |= {
            str(index): (index, -75, DETENT_Z)
            for index in LAYOUT["cord"]["rail_detents"]
            if index not in (400, x)
        }
        record["cord_margin_px"] = round(
            -pixel(scene, camera_obj, (x, 0, ANCHOR_Z - ROPE_RADIUS))[1], 2
        )
        record["pin_hit"] = ray_hit(scene, camera_obj, marks["pin"])
        if (
            record["cord_margin_px"] <= 36
            or record["pin_hit"] != "Indexing pin handle cap"
        ):
            raise ValueError(
                f"The slide photograph lacks the intended isolated pin and rail: {record}."
            )

    elif original == 3:
        low, high = (
            state.plate_start - PLATE["half_height"],
            state.plate_start + PLATE["half_height"],
        )
        marks = {
            "plate_low": (PLATE["x"], -9, low),
            "plate_high": (PLATE["x"], -9, high),
            "plate_left": (PLATE["x"] - PLATE["half_width"], -9, state.plate_start),
            "plate_right": (PLATE["x"] + PLATE["half_width"], -9, state.plate_start),
            "eye": (PLATE["eye_x"], -16, state.plate_start + PLATE["eye_above_center"]),
            "datum": (STRIP, -75, 200),
            "datum_below": (STRIP, -75, -300),
            "lug_left": (PLATE["eye_x"] - PLATE["lug_half_width"], -10, high + 13),
            "index_bolt": (-11, -81, BRACKET_Z),
        }
        record["plate_hits"] = [
            ray_hit(scene, camera_obj, (PLATE["x"], -9, level))
            for level in (low + 7, high - 7)
        ]
        record["bank_margin_px"] = round(
            -pixel(scene, camera_obj, (PLATE["x"], -74, state.bank_shift + 346))[1], 2
        )
        if (
            record["plate_hits"] != ["Sliding counterweight plate"] * 2
            or record["bank_margin_px"] <= 50
        ):
            raise ValueError(
                f"The lower inspection opening fails its visibility check: {record}."
            )

    elif original in (4, ORACLE):
        final = original == ORACLE
        marks = {"datum": (STRIP, -75, 200), "index_bolt": (-11, -81, BRACKET_Z)}
        marks |= {f"datum_{z}": (STRIP, -75, z) for z in range(300, 1300, 100)}
        marks |= {
            letter: (PLATE["x"], -80, z)
            for letter, z in keepers(capture.variant, state).items()
        }
        marks.update(
            {
                f"{letter}_left": (PLATE["x"] - BANK["hole_radius"], -80, z)
                for letter, z in keepers(capture.variant, state).items()
            }
        )
        marks.update(
            {
                f"{letter}_right": (PLATE["x"] + BANK["hole_radius"], -80, z)
                for letter, z in keepers(capture.variant, state).items()
            }
        )
        record["keeper_center_hits"] = {
            letter: ray_hit(scene, camera_obj, marks[letter]) for letter in OPTIONS
        }
        covered = [
            letter
            for letter, hit in record["keeper_center_hits"].items()
            if "plate" in hit.lower()
        ]
        if covered != ([verdict(capture.variant, state)] if final else []):
            raise ValueError(
                f"The keeper view disagrees with the intended plate state: {record}."
            )
        if not final:
            highest = state.plate_start + PLATE["eye_above_center"] + 12
            record["plate_margin_px"] = round(
                pixel(scene, camera_obj, (PLATE["eye_x"], -15, highest))[1]
                - scene.render.resolution_y,
                2,
            )
            if record["plate_margin_px"] <= 16:
                raise ValueError(
                    f"The starting plate is in the keeper photograph: {record}."
                )

    record["pixels"] = {
        key: pixel(scene, camera_obj, point) for key, point in marks.items()
    }
    return record


def workshop(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    scene = g.scene()
    g.configure_render(
        scene, preset.width, preset.height, preset.threads, preset.samples
    )
    scene.cycles.device = "CPU"
    scene.cycles.max_bounces = 3
    scene.render.image_settings.color_mode = "RGB"
    scene.world.use_nodes = True
    bg = scene.world.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (0.73, 0.78, 0.86, 1)
    bg.inputs["Strength"].default_value = 0.58
    for position, target, size, watts in (
        ((-1.2, -2.4, 3.6), (0.0, 0, 1.3), 3.0, 760),
        ((1.8, -1.6, 2.5), (0.1, 0, 1.5), 2.2, 460),
    ):
        light = area(position, size, watts)
        light.rotation_euler = (
            (Vector(target) - light.location).to_track_quat("-Z", "Y").to_euler()
        )

    colors = {
        "wall": ((0.53, 0.48, 0.39), 0.82),
        "concrete": ((0.23, 0.23, 0.22), 0.9),
        "frame": ((0.075, 0.145, 0.161), 0.62),
        "rim": ((0.30, 0.36, 0.35), 0.43),
        "steel": ((0.40, 0.44, 0.40), 0.39),
        "plate": ((0.32, 0.37, 0.34), 0.53),
        "dark": ((0.022, 0.030, 0.032), 0.77),
        "iron": ((0.075, 0.085, 0.085), 0.51),
        "yellow": ((0.76, 0.42, 0.035), 0.53),
        "cord": ((0.95, 0.61, 0.085), 0.81),
        "index": ((0.60, 0.27, 0.037), 0.65),
        "screen": ((0.20, 0.32, 0.35), 0.68),
        "plywood": ((0.38, 0.24, 0.112), 0.70),
        "wood": ((0.25, 0.091, 0.04), 0.61),
        "Blue": ((0.032, 0.23, 0.66), 0.46),
        "Red": ((0.63, 0.028, 0.027), 0.46),
        "Orange": ((0.84, 0.225, 0.012), 0.46),
        "Green": ((0.039, 0.405, 0.11), 0.46),
    }
    dressed = request.stage != "prototype"
    if dressed:
        scene.view_settings.exposure = -0.82
        scene.view_settings.look = "AgX - Medium High Contrast"
    materials = {
        name: surface(name, color, roughness, dressed)
        for name, (color, roughness) in colors.items()
    }
    room(materials, dressed, request.extra_clutter)
    frame(materials)
    cage(materials)
    mover = Moving(materials)
    banks = {variant: Bank(variant, materials) for variant in VARIANTS}

    def prepare(capture: Capture) -> Scene:
        control, original = capture_id(capture.view.id)
        state = verified_state(control)
        _, _, _, size = camera(capture.view.id)
        scene.render.resolution_x, scene.render.resolution_y = size
        mover.place(state, original)
        for variant, bank in banks.items():
            bank.place(state.bank_shift, variant == capture.variant)
        return scene

    def finish(output: Path, rendered: list[RenderedCapture]) -> Record:
        return {
            "authored_layout": layout,
            "stage": request.stage,
            "extra_clutter": request.extra_clutter,
            "direct_geometry_without_secondary_rays": True,
            "answers": {
                variant: {
                    str(index): verdict(variant, verified_state(index))
                    for index in (0, *SOURCES)
                }
                for variant in VARIANTS
            },
            "captures_inspected": [
                {
                    "variant": item.capture.variant,
                    "view": item.capture.view.id,
                    "sha256": item.sha256,
                    "path": item.capture.relative_path.as_posix(),
                    "findings": item.findings,
                }
                for item in rendered
            ],
        }

    return CaptureSession(prepare, inspect_capture=inspect, finish_pool=finish)
