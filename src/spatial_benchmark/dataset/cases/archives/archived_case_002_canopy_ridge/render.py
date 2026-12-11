"""Render the garden-centre and check real evaluated geometry against each source camera."""

from collections.abc import Iterable
from itertools import product
from math import cos, hypot, pi, sin
from pathlib import Path
from random import Random

import bpy
from bpy_extras.object_utils import world_to_camera_view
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
from spatial_benchmark.dataset.cases.archives.archived_case_002_canopy_ridge.layout import (
    CONTROL_VIEWS,
    EAVES,
    EAVE_HEIGHT,
    HEADER,
    PAD_HALF,
    PAD_X,
    PAD_Y,
    RIB_DEPTH,
    RIBS,
    ROOF_LENGTH,
    STATES,
    Point,
    answer,
    intersection,
    strip,
)

Scene, Obj, Material = bpy.types.Scene, bpy.types.Object, bpy.types.Material
RGB = tuple[float, float, float]
Pixel = tuple[float, float]


def textured(name: str, color: RGB, dressed: bool, frequency: float = 20) -> Material:
    result = g.material(name, color, shader="diffuse")
    if dressed:
        nodes, links = result.node_tree.nodes, result.node_tree.links
        diffuse = nodes.get("Diffuse BSDF")
        noise = nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = frequency
        noise.inputs["Detail"].default_value = 3
        coords = nodes.new("ShaderNodeTexCoord")
        links.new(coords.outputs["Object"], noise.inputs["Vector"])
        tint = nodes.new("ShaderNodeValToRGB")
        tint.color_ramp.elements[0].color = (*(c * 0.73 for c in color), 1)
        tint.color_ramp.elements[1].color = (*(c * 1.17 for c in color), 1)
        links.new(noise.outputs["Fac"], tint.inputs["Fac"])
        links.new(tint.outputs["Color"], diffuse.inputs["Color"])
        bump = nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = 0.16
        bump.inputs["Distance"].default_value = 0.005
        links.new(noise.outputs["Fac"], bump.inputs["Height"])
        links.new(bump.outputs["Normal"], diffuse.inputs["Normal"])
    return result


def mesh(
    scene: Scene,
    name: str,
    vertices: list[Point],
    faces: list[tuple[int, ...]],
    materials: Iterable[Material],
) -> Obj:
    data = bpy.data.meshes.new(name)
    data.from_pydata(vertices, [], faces)
    data.update()
    obj = bpy.data.objects.new(name, data)
    scene.collection.objects.link(obj)
    for material in materials:
        data.materials.append(material)
    return obj


def box(name: str, lo: Point, hi: Point, material: Material, bevel: float = 0) -> Obj:
    return cube(
        name,
        tuple((a + b) * 0.5 for a, b in zip(lo, hi, strict=True)),
        tuple(b - a for a, b in zip(lo, hi, strict=True)),
        material,
        bevel,
    )


def stencil(
    scene: Scene,
    value: str,
    at: Point,
    size: float,
    material: Material,
    rotation: tuple[float, float, float],
) -> Obj:
    curve = bpy.data.curves.new(value, "FONT")
    curve.body, curve.align_x, curve.align_y, curve.size = (
        value,
        "CENTER",
        "CENTER",
        size,
    )
    obj = bpy.data.objects.new(value, curve)
    scene.collection.objects.link(obj)
    obj.location, obj.rotation_euler = at, rotation
    curve.materials.append(material)
    return obj


def paving(scene: Scene, mats: dict[str, Material]) -> None:
    box("Paving grout bed", (-30, -22, -0.12), (30, 26, -0.009), mats["grout"])
    vertices, faces = [], []
    for x, y in product(range(-31, 32), range(-24, 34)):
        first = len(vertices)
        tiles = ((0.009, 0.009), (0.741, 0.009), (0.741, 0.741), (0.009, 0.741))
        vertices.extend((x * 0.75 + a, y * 0.75 + b, 0) for a, b in tiles)
        faces.append(tuple(range(first, first + 4)))
    surface = mesh(
        scene,
        "Square stone pavers at 0.75 m spacing",
        vertices,
        faces,
        [mats[f"paving-{i}"] for i in range(6)],
    )
    rng = Random(900)
    for p in surface.data.polygons:
        p.material_index = rng.randrange(6)
    for y in (-4.5, -3.75, 0.0, 3.75):
        box(
            "Transverse drainage joint",
            (-9, y - 0.024, -0.005),
            (9, y + 0.024, 0.003),
            mats["drain"],
        )
    for x in EAVES:
        box(
            "Rail footing ground line",
            (x - 0.030, -4.5, -0.004),
            (x + 0.030, 7, 0.003),
            mats["drain"],
        )
    for letter, x in PAD_X.items():
        box(
            f"Pad {letter} perimeter",
            (x - PAD_HALF, PAD_Y[0], -0.005),
            (x + PAD_HALF, PAD_Y[1], 0.003),
            mats["pad-border"],
        )
        box(
            f"Pad {letter} limestone",
            (x - PAD_HALF + 0.031, PAD_Y[0] + 0.036, -0.004),
            (x + PAD_HALF - 0.031, PAD_Y[1] - 0.036, 0.004),
            mats["pad"],
        )
        text = stencil(scene, letter, (x, 1.52, 0.006), 1.02, mats["ink"], (0, 0, 0))
        text.scale.y = 2.55


def frame(mats: dict[str, Material]) -> list[Obj]:
    rails = []
    for side, x in enumerate(EAVES):
        inward = 1 - side * 2
        a, b = sorted((x, x + inward * 0.154))
        for y in (0.0, 2.79, 5.59, 6.83):
            box(
                f"Canopy upright {side}",
                (a, y, 0),
                (b, y + 0.145, 2.9),
                mats["steel"],
                0.008,
            )
            box(
                f"Upright shoe {side}",
                (a - 0.045, y - 0.038, 0.004),
                (b + 0.045, y + 0.173, 0.042),
                mats["steel"],
                0.004,
            )
        a, b = sorted((x - inward * 0.026, x + inward * 0.14))
        rails.append(
            box(
                f"Eave seat rail {side}",
                (a, 0, 2.865),
                (b, ROOF_LENGTH, EAVE_HEIGHT - RIB_DEPTH),
                mats["steel"],
            )
        )
    return rails


def marquee(scene: Scene, mats: dict[str, Material], dressed: bool) -> Obj:
    lo, hi = HEADER
    structure = box("Solid opaque timber marquee", lo, hi, mats["marquee"])
    for a, b in ((-3.65, -3.44), (3.44, 3.65)):
        box(
            "Entry marquee steel pier",
            (a, -0.82, 0),
            (b, -0.34, 2.35),
            mats["steel"],
            0.01,
        )
        box(
            "Pier anchor plate",
            (a - 0.065, -0.89, 0.002),
            (b + 0.065, -0.31, 0.034),
            mats["steel"],
            0.008,
        )
    box(
        "Store directory sign slab",
        (-2.80, -3.376, 3.51),
        (2.80, -3.32, 5.45),
        mats["sign"],
        0.018,
    )
    stencil(
        scene, "FIELD & FERN", (0, -3.38, 4.88), 0.64, mats["ivory"], (pi / 2, 0, 0)
    )
    stencil(
        scene,
        "G A R D E N   C E N T R E",
        (0, -3.38, 4.06),
        0.25,
        mats["ivory"],
        (pi / 2, 0, 0),
    )
    if dressed:
        for index in range(31):
            z = 2.43 + index * 0.126
            board = mats[f"board-{index % 4}"]
            box(
                "Western red cedar front lap board",
                (-3.54, -3.335, z),
                (3.54, -3.275, z + 0.109),
                board,
                0.004,
            )
            for a, b in ((-3.562, -3.538), (3.538, 3.562)):
                box(
                    "Cedar returned lap board",
                    (a, -3.29, z),
                    (b, -0.279, z + 0.109),
                    board,
                    0.004,
                )
        for z in (2.32, 6.405):
            box(
                "Folded marquee flashing",
                (-3.57, -3.345, z),
                (3.57, -0.251, z + 0.064),
                mats["steel"],
                0.005,
            )
    return structure


def roof_light_isolation(obj: Obj) -> None:
    # Use static diffuse fill so the hidden-pitch control has no shadows or reflections.
    obj.visible_shadow = False
    obj.visible_diffuse = False
    obj.visible_glossy = False
    obj.visible_transmission = False
    obj.visible_volume_scatter = False


def roof(
    scene: Scene, state: tuple[int, int], mats: dict[str, Material], dressed: bool
) -> dict[str, list[Obj]]:
    pieces: dict[str, list[Obj]] = {"left": [], "right": [], "ridge": []}
    for side, name in enumerate(("left", "right")):
        eave, peak = strip(state, side)

        def prism(
            part: str, front: float, back: float, depth: float, material: Material
        ) -> Obj:
            points = [
                (x, y, z + offset)
                for x, _, z in (eave, peak)
                for y in (front, back)
                for offset in (0.0, -depth)
            ]
            faces = [
                (0, 4, 6, 2),
                (1, 3, 7, 5),
                (0, 1, 5, 4),
                (2, 6, 7, 3),
                (0, 2, 3, 1),
                (4, 5, 7, 6),
            ]
            return mesh(scene, f"{name} {part}", points, faces, [material])

        # Skin and straight steel rakes share the same top plane.
        pieces[name].append(
            prism("galvanized flat roof face", 0, ROOF_LENGTH, 0.022, mats["roof"])
        )
        for index, y in enumerate(RIBS):
            pieces[name].append(
                prism(
                    f"rake {index}",
                    y - (0.003 if index == 0 else 0),
                    y + 0.047,
                    RIB_DEPTH,
                    mats["rake"],
                )
            )
        if dressed:
            for index in range(1, 14):
                y = index * 0.5
                pieces[name].append(
                    prism("rolled seam", y, y + 0.008, 0.026, mats["seam"])
                )
    x, z = map(float, intersection(state))
    pieces["ridge"].append(
        box(
            "Folded ridge cap",
            (x - 0.035, 0, z - 0.050),
            (x + 0.035, ROOF_LENGTH + 0.01, z + 0.038),
            mats["steel"],
        )
    )
    for obj in (ob for group in pieces.values() for ob in group):
        roof_light_isolation(obj)
    return pieces


def surround(
    scene: Scene, mats: dict[str, Material], dressed: bool, extra: bool
) -> list[str]:
    box("Rear garden-centre screening", (-15, 9.47, 0), (15, 9.70, 2.59), mats["fence"])
    if not dressed:
        return []
    for index in range(-28, 29):
        x = index * 0.48
        box(
            "Rear vertical screening lath",
            (x, 9.44, 0.07),
            (x + 0.033, 9.51, 2.62),
            mats["steel"],
        )
    box(
        "Fence top flashing",
        (-15.05, 9.42, 2.585),
        (15.05, 9.73, 2.649),
        mats["steel"],
        0.008,
    )
    rng = Random(903)
    for x0 in (-5.1, 3.5):
        box(
            "Nursery display bench",
            (x0, 5.46, 0.61),
            (x0 + 1.60, 6.15, 0.70),
            mats["marquee"],
            0.015,
        )
        for x, y in product((x0 + 0.07, x0 + 1.49), (5.49, 6.06)):
            box(
                "Nursery bench leg",
                (x, y, 0),
                (x + 0.06, y + 0.06, 0.61),
                mats["steel"],
                0.006,
            )
        for ix, iy in product(range(5), range(2)):
            x, y = x0 + 0.18 + ix * 0.31, 5.63 + iy * 0.34
            bpy.ops.mesh.primitive_cone_add(
                vertices=20,
                radius1=0.069,
                radius2=0.095,
                depth=0.13,
                location=(x, y, 0.765),
            )
            pot = bpy.context.object
            pot.name = "Terracotta nursery pot"
            pot.data.materials.append(mats["terra"])
            for leaf in range(9):
                angle = leaf * 2.39 + rng.uniform(-0.20, 0.20)
                dx, dy = cos(angle), sin(angle)
                reach, z = rng.uniform(0.105, 0.25), rng.uniform(0.95, 1.29)
                x1, y1 = x + dx * reach * 0.6, y + dy * reach * 0.6
                vertices = [
                    (x, y, 0.815),
                    (x1 - dy * 0.048, y1 + dx * 0.048, z - 0.041),
                    (x + dx * reach, y + dy * reach, z),
                    (x1 + dy * 0.048, y1 - dx * 0.048, z - 0.041),
                ]
                mesh(
                    scene,
                    "Nursery broad leaf",
                    vertices,
                    [(0, 1, 2, 3)],
                    [mats[f"leaf-{leaf % 3}"]],
                )
    clutter = []
    if extra:
        for x, y in ((-8.8, 5.2), (8.5, 4.7), (8.2, 6.3), (-7.4, 7.8)):
            obj = box(
                "Optional unopened soil bag",
                (x, y, 0.05),
                (x + 0.49, y + 0.33, 0.23),
                mats["bag"],
                0.061,
            )
            roof_light_isolation(obj)
            clutter.append(obj.name)
        for x, y in ((-7.3, 5.6), (7.7, 7.5)):
            obj = box(
                "Optional low courier crate",
                (x, y, 0.01),
                (x + 0.53, y + 0.37, 0.25),
                mats["terra"],
                0.017,
            )
            roof_light_isolation(obj)
            clutter.append(obj.name)
    return clutter


def polygon_hull(points: list[Pixel]) -> list[Pixel]:
    def area(a: Pixel, b: Pixel, c: Pixel) -> float:
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])

    halves = []
    ordered = sorted(set(points))
    for seq in (ordered, ordered[::-1]):
        boundary: list[Pixel] = []
        for p in seq:
            while len(boundary) > 1 and area(boundary[-2], boundary[-1], p) <= 0:
                boundary.pop()
            boundary.append(p)
        halves.extend(boundary[:-1])
    return halves


def silhouette_margin(boundary: list[Pixel], points: list[Pixel]) -> float:
    return min(
        ((b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]))
        / hypot(b[0] - a[0], b[1] - a[1])
        for a, b in zip(boundary, boundary[1:] + boundary[:1], strict=True)
        for p in points
    )


def vertices(objects: Iterable[Obj]) -> list[Point]:
    return [
        tuple(obj.matrix_world @ v.co) for obj in objects for v in obj.data.vertices
    ]


def canopy(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    scene = g.scene()
    g.configure_render(
        scene, preset.width, preset.height, preset.threads, preset.samples
    )
    scene.cycles.use_denoising = request.stage != "prototype"
    scene.cycles.max_bounces = 2
    scene.world.use_nodes = True
    world = scene.world.node_tree.nodes.get("Background")
    world.inputs["Color"].default_value = (0.73, 0.81, 0.89, 1)
    world.inputs["Strength"].default_value = 0.86
    sky = scene.world.node_tree.nodes.new("ShaderNodeBackground")
    sky.inputs["Color"].default_value = (0.43, 0.62, 0.72, 1)
    output = scene.world.node_tree.nodes.get("World Output")
    path = scene.world.node_tree.nodes.new("ShaderNodeLightPath")
    mixer = scene.world.node_tree.nodes.new("ShaderNodeMixShader")
    links = scene.world.node_tree.links
    links.new(path.outputs["Is Camera Ray"], mixer.inputs[0])
    links.new(world.outputs[0], mixer.inputs[1])
    links.new(sky.outputs[0], mixer.inputs[2])
    links.new(mixer.outputs[0], output.inputs["Surface"])
    dressed = request.stage != "prototype"
    colors = {
        "grout": (0.20, 0.18, 0.155),
        "drain": (0.105, 0.135, 0.13),
        "pad-border": (0.20, 0.22, 0.18),
        "pad": (0.73, 0.66, 0.51),
        "ink": (0.035, 0.043, 0.038),
        "steel": (0.065, 0.13, 0.12),
        "roof": (0.28, 0.37, 0.34),
        "rake": (0.115, 0.19, 0.17),
        "seam": (0.22, 0.29, 0.26),
        "sign": (0.045, 0.15, 0.115),
        "ivory": (0.91, 0.80, 0.53),
        "marquee": (0.34, 0.215, 0.11),
        "fence": (0.15, 0.24, 0.19),
        "terra": (0.50, 0.20, 0.105),
        "bag": (0.37, 0.29, 0.18),
    }
    colors.update(
        {
            f"paving-{i}": (tone, tone * 0.89, tone * 0.72)
            for i, tone in enumerate((0.31, 0.33, 0.34, 0.35, 0.36, 0.38))
        }
    )
    colors.update(
        {
            f"board-{i}": (tone, tone * 0.61, tone * 0.36)
            for i, tone in enumerate((0.32, 0.35, 0.37, 0.35))
        }
    )
    colors.update(
        {
            f"leaf-{i}": (0.075, shade, 0.07)
            for i, shade in enumerate((0.27, 0.31, 0.38))
        }
    )
    mats = {
        name: textured(
            name,
            color,
            dressed and name.startswith(("paving", "board", "marquee", "fence", "pad")),
            42 if name.startswith("paving") else 12,
        )
        for name, color in colors.items()
    }
    paving(scene, mats)
    rails = frame(mats)
    blocker = marquee(scene, mats, dressed)
    bg = surround(scene, mats, dressed, request.extra_clutter)
    all_roofs = {
        name: roof(scene, slopes, mats, dressed) for name, slopes in STATES.items()
    }
    view_layer = bpy.context.view_layer
    for group in all_roofs.values():
        for items in group.values():
            for obj in items:
                obj.hide_render = True
                obj.hide_set(True)
    view_layer.update()

    def state_key(capture: Capture) -> str:
        return CONTROL_VIEWS[capture.view.id][0] if capture.private else capture.variant

    def prepare(capture: Capture) -> Scene:
        active = state_key(capture)
        for name, group in all_roofs.items():
            for items in group.values():
                for obj in items:
                    obj.hide_render = name != active
                    obj.hide_set(name != active)
        return scene

    def inspect(scene: Scene, camera: Obj, capture: Capture) -> Record:
        width, height = preset.width, preset.height
        active = state_key(capture)
        side = CONTROL_VIEWS[capture.view.id][1] if capture.private else capture.view.id
        name = "left" if side == 1 else "right"
        other = "right" if side == 1 else "left"
        group = all_roofs[active]

        def screen(point: Point) -> Pixel:
            u, v, _ = world_to_camera_view(scene, camera, Vector(point))
            return u * width, (1 - v) * height

        bounds = vertices([blocker])
        border = polygon_hull([screen(p) for p in bounds])
        forehead = max(p[1] for p in bounds)
        ridge, far = (vertices(group[key]) for key in ("ridge", other))
        margins = {
            "ridge": silhouette_margin(border, [screen(p) for p in ridge]),
            "opposite_roof": silhouette_margin(border, [screen(p) for p in far]),
        }
        if min(p[1] for p in ridge + far) <= forehead or min(margins.values()) < 12:
            raise ValueError(
                f"Canopy occlusion contract failed in {active} camera {capture.view.id}: {margins}"
            )
        skin = [p for key in ("left", "right") for p in vertices([group[key][0]])]
        rafter = [p for key in ("left", "right") for p in vertices(group[key][1:])]
        rail = max(p[2] for p in vertices(rails))
        gaps = {
            "header_y": min(p[1] for p in skin + rafter) - forehead,
            "skin_to_rail_z": min(p[2] for p in skin) - rail,
            "rake_to_rail_z": min(p[2] for p in rafter) - rail,
        }
        if (
            gaps["header_y"] < 0.25
            or gaps["skin_to_rail_z"] < 0.05
            or abs(gaps["rake_to_rail_z"]) > 0.0001
        ):
            raise ValueError(f"Canopy elements interfere in {active}: {gaps}")
        return {
            "state": active,
            "camera_side": side,
            "near_face": name,
            "silhouette_margin_px": margins,
            "build_clearance_m": gaps,
            "ridge_xz_m": [str(x) for x in intersection(STATES[active])],
            "image_size": [width, height],
        }

    def finish(output: Path, captures: list[RenderedCapture]) -> Record:
        return {
            "authored_layout": layout,
            "stage": request.stage,
            "background_props": bg,
            "answers": {name: answer(slopes) for name, slopes in STATES.items()},
            "captures_inspected": [
                {
                    "variant": item.capture.variant,
                    "view": item.capture.view.id,
                    "sha256": item.sha256,
                    "path": item.capture.relative_path.as_posix(),
                    "camera": item.camera,
                    "findings": item.findings,
                }
                for item in captures
            ],
        }

    return CaptureSession(prepare, inspect, finish_pool=finish)
