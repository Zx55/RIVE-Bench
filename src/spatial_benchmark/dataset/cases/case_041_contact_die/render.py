"""CPU Blender render stations for the die, guides, and retracted probe frame."""

from __future__ import annotations

from math import pi, sqrt
from pathlib import Path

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
from spatial_benchmark.dataset.case import RenderPreset

from .geometry import track, vertices
from .layout import (
    BED_Z,
    CAMERA_PRESETS,
    DATUMS,
    GATE_CENTER_M,
    GATE_CLEAR_M,
    GATE_DEPTH_M,
    GATE_HEIGHT_M,
    HALF_M,
    PITCH_M,
    UNIT_M,
    view_role,
)

Obj = bpy.types.Object
Scene = bpy.types.Scene
Mat = bpy.types.Material
XYZ = tuple[float, float, float]
COLORS = {
    "steel": (0.082, 0.18, 0.18),
    "band": (0.11, 0.16, 0.165),
    "body": (0.067, 0.135, 0.146),
    "edge": (0.17, 0.24, 0.232),
    "bearing": (0.34, 0.38, 0.325),
    "recess": (0.042, 0.072, 0.069),
    "worktop": (0.29, 0.245, 0.18),
    "wall": (0.37, 0.42, 0.39),
    "storage": (0.39, 0.29, 0.19),
    "gate": (0.33, 0.245, 0.17),
    "dark": (0.087, 0.106, 0.115),
    "paper": (0.56, 0.51, 0.40),
}
MARKS = {
    "amber": (0.94, 0.28, 0.021),
    "teal": (0.014, 0.65, 0.52),
    "cream": (0.76, 0.66, 0.43),
    "white": (0.74, 0.81, 0.71),
    "wood": (0.56, 0.36, 0.16),
    "brass": (0.87, 0.46, 0.022),
    "joint": (0.54, 0.69, 0.60),
    "probe": (0.24, 0.53, 0.77),
    "pad-ref": (0.42, 0.27, 0.64),
    "probe-ref-0": (0.64, 0.21, 0.55),
    "probe-ref-2": (0.67, 0.28, 0.26),
    "letters": (0.027, 0.055, 0.058),
    "guide": (0.22, 0.35, 0.32),
    "face-xn": (0.55, 0.46, 0.86),
    "face-xp": (0.46, 0.30, 0.75),
    "face-yn": (0.26, 0.70, 0.82),
    "face-yp": (0.17, 0.48, 0.86),
    "face-zp": (0.56, 0.73, 0.40),
    "face-zn": (0.30, 0.76, 0.37),
}


def pallet() -> dict[str, Mat]:
    return {
        **{
            key: g.material(key, value, shader="diffuse")
            for key, value in COLORS.items()
        },
        **{key: g.material(key, value) for key, value in MARKS.items()},
    }


def text(
    body: str,
    center: XYZ,
    size: float,
    material: Mat,
    tilt: float = 0.0,
    twist: float = 0.0,
) -> Obj:
    curve = bpy.data.curves.new(body, "FONT")
    curve.body = body
    curve.align_x = "CENTER"
    curve.align_y = "CENTER"
    curve.size = size
    obj = bpy.data.objects.new(body, curve)
    obj.location = center
    obj.rotation_euler = (tilt, 0, twist)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(material)
    return obj


def disc(
    name: str, point: XYZ, radius: float, depth: float, axis: int, material: Mat
) -> Obj:
    rotations = ((0, pi / 2, 0), (pi / 2, 0, 0), (0, 0, 0))
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=64,
        radius=radius,
        depth=depth,
        location=point,
        rotation=rotations[axis],
    )
    obj = bpy.context.object
    obj.name = name
    obj.data.materials.append(material)
    return obj


def background(role: int, mats: dict[str, Mat], dress: bool) -> None:
    center = 0.091 if role in (3, 4) else 0.0
    cube(
        "Main plywood calibration worktop",
        (center, 0.095, BED_Z - 0.019),
        (0.68, 0.60, 0.023),
        mats["worktop"],
        0.006,
    )
    cube(
        "Workshop rear wall",
        (0, -0.33 if role == 2 else 0.33, 1.18),
        (0.88, 0.038, 0.70),
        mats["wall"],
        0.002,
    )
    if dress:
        cube(
            "Closed tool wallet",
            (-0.115, 0.082, 0.879),
            (0.071, 0.084, 0.009),
            mats["storage"],
            0.003,
        )
        cube(
            "Folded cleaning cloth",
            (0.116, 0.086, 0.867),
            (0.059, 0.079, 0.011),
            mats["band"],
            0.004,
        )
        cube(
            "Paper sampling card",
            (0.13, -0.066, 0.868),
            (0.090, 0.070, 0.003),
            mats["paper"],
            0.002,
        )
        for index, base in enumerate(
            ((0.222, -0.025), (0.243, -0.031), (0.275, -0.02))
        ):
            disc(
                f"Bench fastener {index}",
                (*base, 0.876),
                0.0048,
                0.004,
                2,
                mats["band"],
            )


def datums(
    mats: dict[str, Mat], location: tuple[float, float], z: float, size: float = 0.002
) -> list[XYZ]:
    points = []
    for (x, y), color in DATUMS:
        p = (location[0] + x * PITCH_M, location[1] + y * PITCH_M, z)
        disc(f"{color} keyed datum screw", p, size, 0.0007, 2, mats[color])
        points.append(p)
    return points


def bench_plate(mats: dict[str, Mat], witness: str) -> None:
    cube(
        "Keyed seated square",
        (0, 0, BED_Z - 0.005),
        (0.101, 0.101, 0.010),
        mats["band"],
        0.0015,
    )
    cube(
        "Marked six centimeter bearing seat",
        (0, 0, BED_Z - 0.0006),
        (0.060, 0.060, 0.0012),
        mats["bearing"],
        0,
    )
    datums(mats, (0, 0), BED_Z + 0.00024, 0.0025)
    text(witness, (0.0, -0.0454, BED_Z + 0.00058), 0.0051, mats["white"])


def face_tag(axis: int, sign: int) -> str:
    return f"face-{'xyz'[axis]}{'p' if sign > 0 else 'n'}"


def exact_point(axis: int, side: float, u: float, v: float, center_z: float) -> XYZ:
    values = [0.0, 0.0, center_z]
    pair = [i for i in range(3) if i != axis]
    values[axis] += side
    values[pair[0]] += u
    values[pair[1]] += v
    return tuple(values)


def face_markings(
    mats: dict[str, Mat], axis: int, sign: int, center_z: float, probe: bool = False
) -> list[XYZ]:
    # Four same-color miniature calibrated fiducials, recessed near the face corners.
    pins = []
    for u in (-0.0272, 0.0272):
        for v in (-0.0272, 0.0272):
            offset = 0.00603 if probe else 0.00031
            p = exact_point(axis, sign * (HALF_M + offset), u, v, center_z)
            disc(
                "Face corner calibration pin",
                p,
                0.00082,
                0.00029,
                axis,
                mats[f"probe-ref-{axis}" if probe else face_tag(axis, sign)],
            )
            if probe:
                post = list(p)
                post[axis] -= 0.00190
                disc(
                    "Raised pin register post",
                    tuple(post),
                    0.00084,
                    0.00378,
                    axis,
                    mats["steel"],
                )
            pins.append(p)
    for across in (-0.010, 0.010):
        for transverse in (False, True):
            p = exact_point(
                axis,
                sign * (HALF_M + (0.00222 if probe else 0.00018)),
                across if not transverse else 0.0,
                across if transverse else 0.0,
                center_z,
            )
            sizes = [0.0574, 0.0574, 0.0574]
            sizes[axis] = 0.00024
            tangent = [i for i in range(3) if i != axis]
            sizes[tangent[1 if transverse else 0]] = 0.00026
            cube("Fine recessed face chart groove", p, tuple(sizes), mats["guide"], 0)
    return pins


def starter(mats: dict[str, Mat], node: Record) -> Record:
    bench_plate(mats, "START SEAT")
    z = BED_Z + HALF_M
    cube("Unmoved contact die", (0, 0, z), (2 * HALF_M,) * 3, mats["body"], 0.00026)
    faces = {}
    for axis in range(3):
        for sign in (-1, 1):
            if axis == 2 and sign < 0:
                continue
            faces[face_tag(axis, sign)] = face_markings(mats, axis, sign, z)
    copper = []
    for index, pos in enumerate(node["copper"]):
        (axis,) = [i for i, value in enumerate(pos) if abs(value) == 3]
        p = tuple(UNIT_M * q + (z if i == 2 else 0) for i, q in enumerate(pos))
        inlay = disc(
            f"Brass contact disc {index}", p, 0.0061, 0.0002, axis, mats["brass"]
        )
        # Flush contact inlays have no separate silhouette or shadow.
        inlay.visible_shadow = False
        inlay.visible_diffuse = False
        inlay.visible_glossy = False
        inlay.visible_transmission = False
        inlay.visible_volume_scatter = False
        copper.append({"body": pos, "center": p, "radius_m": 0.0061, "axis": axis})
    disc(
        "Same die roof corner rivet",
        (0.027, 0.0172, z + HALF_M + 0.00045),
        0.00155,
        0.0009,
        2,
        mats["white"],
    )
    return {"face_markers": faces, "copper": copper, "start_body_unchanged": True}


def bench_bed(mats: dict[str, Mat], node: Record, gate: bool) -> Record:
    all_cells, all_links = track(node["routes"])
    if gate:
        cells = {(0, 0), (1, 0), (0, 1), (1, 1)}
        links = {e for e in all_links if e <= cells}
        cube(
            "Fork survey window fixed plate",
            (0.030, 0.027, BED_Z - 0.009),
            (0.143, 0.139, 0.017),
            mats["band"],
            0.0025,
        )
    else:
        cells, links = all_cells, all_links
        cube(
            "Guide bed recessed foundation",
            (0.090, 0.09, BED_Z - 0.009),
            (0.270, 0.270, 0.017),
            mats["recess"],
            0.004,
        )
    for x, y in sorted(cells):
        cube(
            f"Bearing tile {x},{y}",
            (x * PITCH_M, y * PITCH_M, BED_Z - 0.0025),
            (0.0583, 0.0583, 0.005),
            mats["bearing"],
            0,
        )
    joints = []
    for edge in sorted([sorted(v) for v in links]):
        (a, b), (c, d) = edge
        center = ((a + c) * PITCH_M / 2, (b + d) * PITCH_M / 2, BED_Z - 0.00045)
        span = (0.0027, 0.039, 0.0009) if a != c else (0.039, 0.0027, 0.0009)
        cube(f"Flush keyed hinge joint {a},{b}-{c},{d}", center, span, mats["joint"], 0)
        ux, uy = (0, 0.014) if a != c else (0.014, 0)
        for s in (-1, 1):
            disc(
                "Recessed spindle pin head",
                (center[0] + s * ux, center[1] + s * uy, BED_Z),
                0.00078,
                0.00035,
                2,
                mats["dark"],
            )
        joints.append(
            {
                "edge": edge,
                "center": center,
                "surface_upper_z": BED_Z,
                "type": "recessed keyed swivel joint",
            }
        )
    datums(mats, (0, 0), BED_Z + 0.00026, 0.0021)
    text(
        "START",
        (0, 0, BED_Z + 0.00030),
        0.0085,
        mats["letters"],
        twist=pi if gate else 0,
    )
    if not gate:
        datums(mats, (3 * PITCH_M, 3 * PITCH_M), BED_Z + 0.00026, 0.0021)
        text(
            "DOCK", (3 * PITCH_M, 3 * PITCH_M, BED_Z + 0.0003), 0.0085, mats["letters"]
        )
        cube(
            "Inspection state plaque",
            (0.09, 0.231, BED_Z + 0.0002),
            (0.177, 0.013, 0.0010),
            mats["dark"],
            0.0013,
        )
        text(
            "GUIDE BED  /  SELECTOR REMOVED",
            (0.09, 0.231, BED_Z + 0.001),
            0.0078,
            mats["white"],
        )
    else:
        label = vertices(node["routes"][1 - node["active_route"]])[1]
        point = (
            label[0] * GATE_CENTER_M,
            label[1] * GATE_CENTER_M,
            BED_Z + GATE_HEIGHT_M / 2,
        )
        bar(mats, point, closed_axis=0 if label[0] else 1)
        cube(
            "Mounted selector state plaque",
            (0.013, -0.044, BED_Z + 0.0002),
            (0.107, 0.008, 0.0010),
            mats["dark"],
            0.0013,
        )
        text(
            "MOUNTED SELECTOR",
            (0.013, -0.044, BED_Z + 0.001),
            0.0065,
            mats["white"],
            twist=pi,
        )
    return {
        "joints": joints,
        "cells": sorted(cells),
        "mounted": gate,
        "blocked_step": vertices(node["routes"][1 - node["active_route"]])[1]
        if gate
        else None,
    }


def bar(
    mats: dict[str, Mat], location: XYZ, closed_axis: int = 1, wall: bool = False
) -> Obj:
    dim = [0.057, 0.057, 0.011]
    dim[closed_axis] = GATE_DEPTH_M
    if wall:
        dim = (0.011, 0.008, 0.057)
    body = cube(
        "Machined steel selector with end caps",
        location,
        tuple(dim),
        mats["gate"],
        0.00085,
    )
    other = 2 if wall else 1 - closed_axis
    for sign in (-1, 1):
        point = list(location)
        point[other] += sign * 0.024
        point[1 if wall else 2] += -0.0046 if wall else 0.0058
        disc(
            "Selector captive mounting screw",
            tuple(point),
            0.0025,
            0.001,
            1 if wall else 2,
            mats["paper"],
        )
    return body


def dock(mats: dict[str, Mat], node: Record) -> Record:
    bench_plate(mats, "LOCAL PROBE JIG / COMB OFF")
    for side in (-1, 1):
        cube(
            "Dock retracted hinge guide",
            (side * 0.035, 0.034, BED_Z + 0.037),
            (0.006, 0.007, 0.074),
            mats["edge"],
            0.0006,
        )
    z = BED_Z + HALF_M
    faces = {}
    for axis in (0, 2):
        panelpos = exact_point(axis, HALF_M + 0.0011, 0, 0, z)
        size = [0.0608, 0.0608, 0.0608]
        size[axis] = 0.0021
        cube(
            "Empty dock switchable probe comb",
            panelpos,
            tuple(size),
            mats["band"],
            0.0002,
        )
        faces[str(axis)] = face_markings(mats, axis, 1, z, probe=True)
    probe_info = []
    for label, site in node["probes"].items():
        (axis,) = [i for i, v in enumerate(site) if abs(v) == 3]
        values = [v * UNIT_M + (z if i == 2 else 0.0) for i, v in enumerate(site)]
        values[axis] += 0.0041
        disc(
            f"Plunger {label} sleeve and flat contact tip",
            tuple(values),
            0.0033,
            0.0038,
            axis,
            mats["body"],
        )
        values[axis] += 0.002
        disc(
            f"Plunger {label} visible indexed center",
            tuple(values),
            0.0019,
            0.00055,
            axis,
            mats["probe"],
        )
        if axis == 2:
            text(
                label,
                (values[0] + 0.001, values[1] - 0.006, values[2] + 0.00035),
                0.008,
                mats["white"],
            )
        else:
            text(
                label,
                (values[0] + 0.0004, values[1] - 0.006, values[2] + 0.0061),
                0.0073,
                mats["white"],
                tilt=pi / 2,
                twist=pi / 2,
            )
        probe_info.append(
            {
                "label": label,
                "chart_tip_center": values,
                "dock_reference": site,
                "tip_radius_m": 0.0019,
                "axis": axis,
            }
        )
    return {
        "dock_empty": True,
        "probe_centers": probe_info,
        "chart_markers": faces,
        "retracted_during_tip": True,
    }


def spare(mats: dict[str, Mat]) -> Record:
    cube(
        "Vertical spare tool board",
        (0, 0.016, 1.142),
        (0.181, 0.018, 0.160),
        mats["storage"],
        0.006,
    )
    cube(
        "Pegboard hang rail",
        (0, -0.001, 1.186),
        (0.145, 0.006, 0.004),
        mats["band"],
        0.0005,
    )
    for x in range(-6, 7):
        for z in range(-5, 6):
            disc(
                "Pegboard pilot hole",
                (x * 0.012, 0.005, 1.141 + z * 0.012),
                0.0012,
                0.0015,
                1,
                mats["dark"],
            )
    bar(mats, (0.004, -0.006, 1.143), wall=True)
    for z in (1.174, 1.121):
        cube(
            "Visible storage hook",
            (-0.009, -0.010, z),
            (0.019, 0.010, 0.0029),
            mats["edge"],
            0.0005,
        )
    cube(
        "Spare part bin nameplate",
        (0, -0.001, 1.207),
        (0.067, 0.003, 0.013),
        mats["dark"],
        0.0012,
    )
    text("SPARE PARTS", (0, -0.003, 1.207), 0.008, mats["white"], tilt=pi / 2)
    return {"suspended_in_spare_storage": True, "not_attached_to_guide_bed": True}


def add_light(target: XYZ, source: XYZ, size: float, power: float) -> None:
    obj = area(source, size, power)
    obj.rotation_euler = (
        (Vector(target) - obj.location).to_track_quat("-Z", "Y").to_euler()
    )


def keeper(mats: dict[str, Mat], node: Record) -> Record:
    """Photograph the reversible comb shoulder in its actual signed dock socket."""
    cube(
        "Keyed east comb keeper carrier",
        (0, 0, BED_Z - 0.004),
        (0.123, 0.103, 0.014),
        mats["band"],
        0.002,
    )
    datums(mats, (0, 0), BED_Z + 0.0043, 0.0025)
    x = -0.0252 if node["probe_turn"] else 0.0252
    for seat in (-0.0252, 0.0252):
        cube(
            "Compatible keeper seat",
            (seat, 0.012, BED_Z + 0.005),
            (0.013, 0.015, 0.003),
            mats["edge"],
            0.001,
        )
        cube(
            "Square open keeper recess",
            (seat, 0.012, BED_Z + 0.007),
            (0.006, 0.008, 0.001),
            mats["dark"],
            0.0003,
        )
    cube(
        "Installed east comb leaf",
        (0, 0.009, BED_Z + 0.0081),
        (0.087, 0.008, 0.004),
        mats["steel"],
        0.0006,
    )
    cube(
        "Fixed comb local-Y keyed shoulder",
        (x, 0.012, BED_Z + 0.011),
        (0.011, 0.014, 0.004),
        mats["gate"],
        0.001,
    )
    disc(
        "Installed local +Y keeper index",
        (x, 0.012, BED_Z + 0.0133),
        0.00245,
        0.0005,
        2,
        mats["probe"],
    )
    text("EAST COMB / FITTED KEEPER", (0, 0.039, BED_Z + 0.0042), 0.0068, mats["white"])
    text("DOT = COMB LOCAL +Y", (0, -0.013, BED_Z + 0.0042), 0.0059, mats["white"])
    text("−Y AT DOCK", (-0.039, -0.041, BED_Z + 0.0042), 0.0047, mats["white"])
    text("+Y AT DOCK", (0.039, -0.041, BED_Z + 0.0042), 0.0047, mats["white"])
    return {
        "probe_turn": node["probe_turn"],
        "same_mounting_axis": "east X",
        "fitted_index_m": x,
    }


def session(
    layout: Record, request: RenderRequest, preset: RenderPreset
) -> CaptureSession:
    audits = {}

    def prepare(capture: Capture) -> Scene:
        role, name = view_role(capture.variant, capture.view.id)
        node = layout["worlds"][name]
        scene = g.scene()
        g.configure_render(
            scene,
            preset.width,
            preset.height,
            preset.threads,
            request.samples or preset.samples,
        )
        scene.cycles.use_denoising = False
        scene.cycles.max_bounces = 2
        scene.cycles.diffuse_bounces = 0
        scene.view_settings.view_transform = "Standard"
        scene.render.image_settings.color_mode = "RGB"
        scene.world.use_nodes = True
        scene.world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.3
        aim = capture.view.look_at
        add_light(aim, (0.40, -0.42, 1.48), 0.57, 17)
        add_light(aim, (-0.20, 0.31, 1.41), 0.41, 12)
        mats = pallet()
        background(role, mats, request.extra_clutter or preset.background_clutter)
        if role in (1, 2):
            evidence = starter(mats, node)
        elif role in (3, 4):
            evidence = bench_bed(mats, node, gate=role == 4)
        elif role == 5:
            evidence = dock(mats, node)
        elif role == 6:
            evidence = spare(mats)
        else:
            evidence = keeper(mats, node)
        camera = g.perspective(capture.view.eye, aim, capture.view.lens_mm)
        camera.name = capture.view.name
        camera.data.type = "ORTHO"
        camera.data.ortho_scale = CAMERA_PRESETS[role][2]
        if role in (3, 4, 7):
            camera.rotation_euler = (0, 0, pi if role == 4 else 0.0)
        audits[capture.view.id] = {
            "role": role,
            "authored_state": name,
            "witnesses": evidence,
        }
        return scene

    def inspect(scene: Scene, camera: Obj, capture: Capture) -> Record:
        entry = audits[capture.view.id]
        entry["size_px"] = [scene.render.resolution_x, scene.render.resolution_y]
        entry["camera_type"] = camera.data.type
        if entry["role"] in (1, 2, 5):
            witness = entry["witnesses"]
            groups = witness.get("face_markers", witness.get("chart_markers"))
            checks = {}
            normals = camera.matrix_world.to_quaternion() @ Vector((0, 0, 1))
            for key, marks in groups.items():
                axis = int(key) if key.isdigit() else "xyz".index(key[-2])
                sign = 1 if key.isdigit() or key[-1] == "p" else -1
                if normals[axis] * sign <= 0:
                    continue
                checks[key] = []
                for p in marks:
                    uv = world_to_camera_view(scene, camera, Vector(p))
                    if not 0.04 < uv.x < 0.96 or not 0.04 < uv.y < 0.96:
                        raise ValueError(
                            f"Role {entry['role']} chart marker is clipped: {key}."
                        )
                    checks[key].append(
                        [
                            round(uv.x * scene.render.resolution_x, 5),
                            round((1 - uv.y) * scene.render.resolution_y, 5),
                        ]
                    )
            entry["visible_calibration_camera_px"] = checks
        return entry

    def finish(root: Path, captures: list[RenderedCapture]) -> Record:
        bound = {
            "max_body_height_mm": (2 * HALF_M) * sqrt(2) * 1000,
            "gate_active_lateral_clear_mm": GATE_CLEAR_M * 1000,
            "recessed_other_members": True,
            "blocked_branch_witness_forward_height_mm": [5, 6],
            "probe_frame_raised_in_motion": True,
        }
        return {
            "stage": request.stage,
            "authored_layout": layout,
            "sweep": bound,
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

    return CaptureSession(prepare, inspect, finish_pool=finish)
