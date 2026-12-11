"""Evaluate visible mesh geometry in each captured ray chart."""

from math import hypot

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.cases.case_020_plinth_service_rack.fixtures import (
    CROSSBARS,
    GAP_WALL,
    PADS,
    TRAY,
)
from spatial_benchmark.dataset.cases.case_020_plinth_service_rack.layout import (
    ARROW_Y,
    BADGE_LOCATION,
    FACE_Y,
    GAUGE_THICK,
    GAUGE_X,
    GAUGE_Z,
    PEDESTAL_BADGE_Z,
    PIN_DEPTH,
    PLATE_Y,
    PLATE_Z,
    SHOE_BADGE_Z,
    SOCKET_DEPTH,
    XYZ,
)
from spatial_benchmark.dataset.cases.case_020_plinth_service_rack.model import (
    CHOICES,
    LOCATOR_MARKS,
    LOWER_UNDERSIDE,
    PEDESTALS_X,
    PIN_RADIUS,
    SHOES_X,
    SOCKET_RADIUS,
    SOCKETS,
    TRAY_UNDERSIDE,
)
from spatial_benchmark.dataset.cases.case_020_plinth_service_rack.steel import Obj

Scene = bpy.types.Scene


def pixels(scene: Scene, camera: Obj, point: XYZ) -> list[float]:
    uv = world_to_camera_view(scene, camera, Vector(point))
    return [
        round(uv.x * scene.render.resolution_x, 4),
        round((1 - uv.y) * scene.render.resolution_y, 4),
    ]


def first_hit(scene: Scene, point: XYZ, direction: XYZ) -> tuple[str, float]:
    result = scene.ray_cast(bpy.context.evaluated_depsgraph_get(), point, direction)
    return (result[4].name, result[1].z) if result[0] else ("none", 0.0)


def bounds(name: str, axis: int) -> tuple[float, float]:
    part = bpy.data.objects[name]
    coords = [(part.matrix_world @ Vector(local))[axis] for local in part.bound_box]
    return min(coords), max(coords)


def out_of_frame(scene: Scene, camera: Obj, names: list[str]) -> dict[str, float]:
    result = {}
    for name in names:
        part = bpy.data.objects[name]
        points = [
            pixels(scene, camera, tuple(part.matrix_world @ Vector(c)))
            for c in part.bound_box
        ]
        u, v = zip(*points, strict=True)
        outside = max(
            -max(u),
            -max(v),
            min(u) - scene.render.resolution_x,
            min(v) - scene.render.resolution_y,
        )
        if outside <= 4:
            raise ValueError(
                f"Photograph includes unrelated changing mesh {name} at {outside:g} px."
            )
        result[name] = round(outside, 5)
    return result


def front_hit(scene: Scene, x: float, z: float) -> str:
    return first_hit(scene, (x, -3.9, z), (0, 1, 0))[0]


def badge_marks(scene: Scene, camera: Obj, upper: bool) -> Record:
    marks = [
        (f"Roman mark {i}", i, x / 1000 + dx, PEDESTAL_BADGE_Z, -0.200)
        for i, x in enumerate(PEDESTALS_X)
        for dx in ((-0.019, 0.019) if i == 0 else (0,))
    ]
    if not upper:
        marks += [
            (f"Shoe badge {i}", i, x / 1000, SHOE_BADGE_Z, -0.211)
            for i, x in enumerate(SHOES_X)
        ]
    found = [
        {
            "mesh": name,
            "id": i,
            "px": pixels(scene, camera, (x, y, z)),
            "hit": front_hit(scene, x, z),
        }
        for name, i, x, z, y in marks
    ]
    if any(not row["hit"].startswith(row["mesh"]) for row in found):
        raise ValueError(f"Badge registration obscured: {found}.")
    return {"badges": found}


def contact_faces(scene: Scene, camera: Obj, world: Record, upper: bool) -> Record:
    heights = world["top" if upper else "lower"]
    centers = PEDESTALS_X if upper else SHOES_X
    target = (TRAY_UNDERSIDE if upper else LOWER_UNDERSIDE) / 1000
    pad_name = PADS[0 if upper else 1]
    rows = []
    for i, (coord, height) in enumerate(zip(centers, heights, strict=True)):
        pad = f"{pad_name} {i}"
        body = TRAY if upper else f"{CROSSBARS} {i // 2}"
        x, z = coord / 1000, height / 1000
        if (
            abs(bounds(pad, 2)[1] - z) > 0.000001
            or abs(bounds(body, 2)[0] - target) > 0.000001
        ):
            raise ValueError(
                "Evaluated pad and opposing face heights must match the authored geometry."
            )
        front = bounds(pad, 1)[0]
        if abs(front - bounds(body, 1)[0]) > 0.000001 or abs(front - FACE_Y) > 0.000001:
            raise ValueError(
                "Both examined edges must lie at the same photographed depth."
            )
        common_depth = min(bounds(pad, 1)[1], bounds(body, 1)[1]) - front
        px_overlap = min(bounds(pad, 0)[1], bounds(body, 0)[1]) - max(
            bounds(pad, 0)[0], bounds(body, 0)[0]
        )
        if common_depth < 0.18 or px_overlap < 0.22:
            raise ValueError("The actual pad cannot have enough common mating face.")
        ys = [x - 0.07, x, x + 0.07]
        samples = [
            [
                front_hit(scene, u, target + 0.007),
                front_hit(scene, u, z - 0.007),
                front_hit(scene, u, (target + z) / 2)
                if height < target * 1000 - 0.1
                else None,
            ]
            for u in ys
        ]
        for body_hit, pad_hit, gap_hit in samples:
            if body_hit != body or pad_hit != pad or gap_hit not in (None, GAP_WALL):
                raise ValueError(
                    f"Visible {body}/{pad} contact witness is invalid: {samples}."
                )
        rows.append(
            {
                "index": i,
                "body": body,
                "pad": pad,
                "same_depth_mm": round(front * 1000, 5),
                "pad_top_mm": height,
                "opposing_face_mm": round(target * 1000),
                "overlap_mm": [
                    round(px_overlap * 1000, 5),
                    round(common_depth * 1000, 5),
                ],
                "same_depth_edge_pixels": [
                    [
                        pixels(scene, camera, (u, front, target)),
                        pixels(scene, camera, (u, front, z)),
                    ]
                    for u in ys
                ],
                "ray_triplets": samples,
            }
        )
    hidden = (
        list(f"{PADS[1]} {i}" for i in range(4))
        if upper
        else list(f"{PADS[0]} {i}" for i in range(2))
    )
    return {
        "contacts": rows,
        "changed_mesh_outside_px": out_of_frame(scene, camera, hidden),
    } | badge_marks(scene, camera, upper)


def overhead_at(scene: Scene, x: float, y: float) -> tuple[str, float]:
    return first_hit(scene, (x, y, 3.15), (0, 0, -1))


def chart_features(scene: Scene, camera: Obj, world: Record, gauge: bool) -> Record:
    rows = []
    for i, (coord, pattern) in enumerate(
        zip(SHOES_X, world["gauges" if gauge else "shoes"], strict=True)
    ):
        x = coord / 1000 + (GAUGE_X if gauge else 0)
        name = f"Gauge {CHOICES[i]}" if gauge else f"Inspection plate {i}"
        z = GAUGE_Z if gauge else PLATE_Z
        locators = []
        for j, (u, v) in enumerate(LOCATOR_MARKS):
            xy = (x + u / 1000, PLATE_Y + v / 1000)
            marker, top = overhead_at(scene, *xy)
            if marker != f"{name} locator {j}":
                raise ValueError(f"Obscured square on {name}: {marker}.")
            locators.append(pixels(scene, camera, (*xy, top)))
        arrow_position = (x, PLATE_Y + ARROW_Y + 0.010)
        arrow, _ = overhead_at(scene, *arrow_position)
        if arrow != f"{name} alignment arrow":
            raise ValueError(f"Orientation arrow is obscured on {name} by {arrow}.")
        holes = []
        for j, (u, v) in enumerate(SOCKETS[pattern]):
            center = (x + u / 1000, PLATE_Y + v / 1000)
            r = (PIN_RADIUS if gauge else SOCKET_RADIUS) / 1000
            hit, hit_z = overhead_at(scene, *center)
            expected = f"Gauge pin {i}/{j}" if gauge else f"Bore floor {i}"
            offset = 0.003
            inside = [
                overhead_at(scene, center[0] + dx, center[1] + dy)[0]
                for dx, dy in (
                    (r - offset, 0),
                    (offset - r, 0),
                    (0, r - offset),
                    (0, offset - r),
                )
            ]
            outside = [
                overhead_at(scene, center[0] + dx, center[1] + dy)[0]
                for dx, dy in (
                    (r + offset, 0),
                    (-r - offset, 0),
                    (0, r + offset),
                    (0, -r - offset),
                )
            ]
            depth = (
                (GAUGE_Z - GAUGE_THICK - bounds(expected, 2)[0]) if gauge else z - hit_z
            )
            if (
                hit != expected
                or inside != [expected] * 4
                or outside != [name] * 4
                or abs(depth - (PIN_DEPTH if gauge else SOCKET_DEPTH)) > 0.000001
                or hypot(center[0] - x, center[1] - PLATE_Y) > 0.32
            ):
                raise ValueError(
                    f"Actual axis, rim or depth fails for {name}/{j}: {hit}, {inside}, {outside}, {depth}."
                )
            visible_z = hit_z if gauge else z
            holes.append(
                {
                    "center_px": pixels(scene, camera, (*center, visible_z)),
                    "rim_px": [
                        pixels(
                            scene, camera, (center[0] + r * sign, center[1], visible_z)
                        )
                        for sign in (-1, 1)
                    ],
                    "depth_mm": round(depth * 1000, 5),
                    "center_mesh": hit,
                    "inner_hits": inside,
                    "outer_hits": outside,
                }
            )
        if not gauge:
            mark = overhead_at(
                scene, x + BADGE_LOCATION[0], PLATE_Y + BADGE_LOCATION[1]
            )[0]
            if mark != f"Inspection badge {i}":
                raise ValueError(f"Missing permanent shoe/plate badge on {name}.")
        rows.append(
            {
                "name": name,
                "locators": locators,
                "arrow_px": pixels(scene, camera, (*arrow_position, z)),
                "orientation_px": [
                    pixels(scene, camera, (x, PLATE_Y + ARROW_Y + v, z))
                    for v in (-0.020, 0.016)
                ],
                "circles": holes,
                "badge_px": pixels(
                    scene,
                    camera,
                    (x + BADGE_LOCATION[0], PLATE_Y + BADGE_LOCATION[1], z),
                ),
            }
        )
    hidden = (
        list(f"{PADS[0]} {i}" for i in range(2))
        + list(f"{PADS[1]} {i}" for i in range(4))
        if not gauge
        else [f"Inspection plate {i}" for i in range(4)]
    )
    return {
        "charts": rows,
        "changed_mesh_outside_px": out_of_frame(scene, camera, hidden),
    }
