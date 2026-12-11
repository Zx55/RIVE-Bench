"""Bound the registered bearings and catch regions from marked originals."""

from itertools import product
from math import atan, atan2, ceil, floor, radians, tan
from pathlib import Path

import numpy as np
from PIL import Image

from spatial_benchmark.dataset.artifacts import read_json
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.packets.originals import original_images
from spatial_benchmark.verification.evidence.floor_bounds import Band, FloorBounds

METRE = 1000


def mm(band: Band) -> list[int]:
    return [floor(METRE * band[0] - 1e-5), ceil(METRE * band[1] + 1e-5)]


def enclosed(values: list[float]) -> Band:
    return min(values), max(values)


def mark(pixel: list[float], radius: float, raster: tuple[int, int]) -> None:
    if len(pixel) != 2 or radius <= 0 or radius > 5:
        raise ValueError(f"Invalid RGB mark or tolerance: {pixel}, {radius}.")
    if not all(radius < val < n - radius for val, n in zip(pixel, raster, strict=True)):
        raise ValueError(f"Out-of-frame RGB marker: {pixel}.")


def floor_model(row: Record, raster: tuple[int, int]) -> FloorBounds:
    fiducials = row["grid"]
    if len(fiducials) < 6:
        raise ValueError(
            "Register the axis markers with at least six surveyed ground intersections."
        )
    radius = row["grid_radius"]
    for point in fiducials:
        mark(point[:2], radius, raster)
    return FloorBounds.fit(fiducials, [radius] * len(fiducials))


def annotated_band(
    model: FloorBounds, row: Record, key: str, raster: tuple[int, int]
) -> tuple[Band, Band]:
    data = row[key]
    mark(data["pixel"], data["radius"], raster)
    result = model.ground_band(data["pixel"], data["radius"])
    # Cover fine paint thickness, floor-seam centre and recess of the guide.
    return tuple(
        (pair[0] + origin - 0.005, pair[1] + origin + 0.005)
        for pair, origin in zip(result, model.tile_origin, strict=True)
    )


def overhead_axis(row: Record, key: str, axis: int, raster: tuple[int, int]) -> Band:
    sample = row[key]
    point = sample["pixel"]
    seam_a, seam_b = sample["horizontal" if axis == 0 else "vertical"]
    radius = sample["radius"]
    seam_radius = sample["seam_radius"]
    mark(point, radius, raster)
    for seam in (seam_a, seam_b):
        mark(seam[:2], seam_radius, raster)
        if abs(seam[1 - axis] - point[1 - axis]) > 1.0:
            raise ValueError(
                "Interpolate between two visible seam crossings on the same image axis."
            )
    da, db = seam_a[axis], seam_b[axis]
    if abs(da - db) < 95:
        raise ValueError("Use at least one full panel to calibrate each floor measure.")
    values = []
    for p, a, b in product(
        (point[axis] - radius, point[axis] + radius),
        (da - seam_radius, da + seam_radius),
        (db - seam_radius, db + seam_radius),
    ):
        values.append(seam_a[2] + (seam_b[2] - seam_a[2]) * (p - a) / (b - a))
    lo, hi = enclosed(values)
    return lo - 0.004, hi + 0.004


def pixel_angle(data: Record, raster: tuple[int, int]) -> Band:
    a, b = data["pixels"]
    radius = data["radius"]
    for point in (a, b):
        mark(point, radius, raster)
    dx, dy = b[0] - a[0], a[1] - b[1]
    if dx < 130:
        raise ValueError("Use the full visible sightline or baseline span.")
    return enclosed(
        [atan2(dy + v, dx + u) for u, v in product((-2 * radius, 2 * radius), repeat=2)]
    )


def reflected_angle(row: Record, rgb: np.ndarray) -> tuple[Band, list[float]]:
    left, right = row["angular_notches"]
    radius = row["notch_radius"]
    roi = row["reflection_roi"]
    raster = (rgb.shape[1], rgb.shape[0])
    for p in (left, right, roi[:2], roi[2:]):
        mark(p, radius, raster)

    lefts = (left[0] - radius, left[0] + radius)
    rights = (right[0] - radius, right[0] + radius)
    x0, y0, x1, y1 = roi
    r, g, b = rgb[y0:y1, x0:x1].astype(float).transpose(2, 0, 1)
    ys, xs = np.nonzero((r > 125) & (r > 2 * g) & (r > 2 * b))
    if len(xs) < 200 or len(xs) > 3000:
        raise ValueError("The red disk reflection cannot be separated from the port.")
    center = [x0 + float(xs.mean()) + 0.5, y0 + float(ys.mean()) + 0.5]

    def off_axis(a: float, b: float, spot: float) -> float:
        focal = (b - a) / (2 * tan(radians(2)))
        return -atan((spot - (a + b) / 2) / focal)

    centers = (center[0] - 1.0, center[0] + 1.0)
    return enclosed(
        [off_axis(a, b, c) for a, b, c in product(lefts, rights, centers)]
    ), center


def screen_shadow(
    row: Record, raster: tuple[int, int], rgb: np.ndarray
) -> tuple[Band, list[float]]:
    model = floor_model(row, raster)
    x0, y0, x1, y1 = row["shadow_roi"]
    # The ink fiducials are outside this window. Read the dark interior in the
    # warm beam by local luminance contrast and allow the visible penumbra.
    patch = rgb[y0:y1, x0:x1].astype(float).mean(axis=2)
    threshold = (float(np.percentile(patch, 17)) + float(np.percentile(patch, 80))) / 2
    yy, xx = np.ogrid[y0:y1, x0:x1]
    radial = (xx - (x0 + x1) / 2) ** 2 + (yy - (y0 + y1) / 2) ** 2
    ys, xs = np.nonzero((patch < threshold) & (radial < 59**2))
    if len(xs) < 1200:
        raise ValueError("The round shadow did not separate from the lit receiver.")
    point = [x0 + float(xs.mean()) + 0.5, y0 + float(ys.mean()) + 0.5]
    mark(point, 2.3, raster)
    relative = model.ground_band(point, 2.3)[0]
    return (
        relative[0] + model.tile_origin[0],
        relative[1] + model.tile_origin[0],
    ), point


def intersect_bearings(
    slope: Band,
    sight_offset: Band,
    waypoint: tuple[Band, Band],
    observer_x: Band,
    mirror: Band,
    shadow_y: Band,
    lamp_x: Band,
) -> Record:
    slope_shift = enclosed(
        [tan(atan(p) + d) - p for p, d in product(slope, sight_offset)]
    )

    def reflection_at(x: Band) -> Band:
        return enclosed(
            [
                ay + m * (2 * seat - ax - px) + delta * (2 * seat - cx - px) + px
                for m, delta, seat, ax, ay, cx, px in product(
                    slope, slope_shift, mirror, *waypoint, observer_x, x
                )
            ]
        )

    def shadow_at(x: Band) -> Band:
        return enclosed(
            [
                2 * sy * (lx - px) / (lx + 6) + px
                for sy, lx, px in product(shadow_y, lamp_x, x)
            ]
        )

    # Physical target and virtual image are on opposite sides of the pane. The
    # caster also lies between the lamp and the receiving board. Tighten this
    # initial common domain once before establishing the final interval bands.
    possible = (-6.0, mirror[1])
    for _ in range(3):
        reflection = reflection_at(possible)
        shadow = shadow_at(possible)
        possible = (
            max(possible[0], 2 * reflection[0] - shadow[1]),
            min(possible[1], 2 * reflection[1] - shadow[0]),
        )
    r, s = mm(reflection), mm(shadow)
    return {
        "reflection": r,
        "shadow": s,
        "center_box_mm": [
            [2 * r[0] - s[1], 2 * r[1] - s[0]],
            [s[0] - r[1], s[1] - r[0]],
        ],
    }


def tray_reads(
    row: Record, raster: tuple[int, int], expected: str, axis: int
) -> Record:
    floors = floor_model(row, raster)
    if sorted(row["tray_marks"]) != list(expected):
        raise ValueError(
            "The two visible tray IDs must bind both guide stripes and rear edge."
        )
    result = {}
    for route, readings in row["tray_marks"].items():
        edges = {
            key: annotated_band(floors, readings, key, raster)[axis]
            for key in ("left", "right")
        }
        rear_wheel = annotated_band(floors, readings, "rear_wheel", raster)[1 - axis]
        # Broad allowance between the contact of the rear wheel and the back
        # edge of the opening. Both are in the same photographed floor panel.
        edges["rear"] = rear_wheel[0] - 0.44, rear_wheel[1] + 0.33
        if edges["right"][0] - edges["left"][1] < 1.0:
            raise ValueError("Visible cart guides did not resolve the inner edges.")
        result[route] = {key: mm(value) for key, value in edges.items()}
    return result


def source(root: Path, geometry: Record, world: Record) -> Record:
    rows = read_json(root / "observations.json")
    declared = rows.get("premises", {})
    if not all(declared.get(k) for k in ("hood", "screen", "lamp", "tray")):
        raise ValueError(
            "The optical and floor registration premises require documented provenance."
        )
    capture = {
        (row["variant"], row["view"]): row for row in world["captures_inspected"]
    }
    metrology = {}
    for variant, originals in original_images(root).items():
        if [frame["view"] for frame in originals] != list(range(1, 7)):
            raise ValueError(
                "Use the ordered hood, screen, lamp, mirror and two cart originals."
            )
        rgb, shape = {}, {}
        marked = {row["view"]: row for row in rows["frames"][variant]}
        for original in originals:
            view = original["view"]
            receipt = capture[(variant, view)]
            if (
                original["sha256"] != marked[view]["sha256"]
                or receipt["sha256"] != original["sha256"]
            ):
                raise ValueError(
                    "Raw mark, selected PNG and evaluated capture hashes do not agree."
                )
            if not marked[view]["support"].strip():
                raise ValueError(
                    "A measurement requires a mark description in the original."
                )
            with Image.open(root / original["path"]) as image:
                rgb[view] = np.array(image.convert("RGB"))
                shape[view] = image.size
            if list(shape[view]) != receipt["findings"]["image_size"]:
                raise ValueError("The source photograph has been resampled.")

        offset, disk = reflected_angle(marked[1], rgb[1])
        shadow_y, shadow = screen_shadow(marked[2], shape[2], rgb[2])
        for view, feature, pixels in (
            (1, "reflected_center_px", disk),
            (2, "shadow_center_px", shadow),
        ):
            rendered = capture[(variant, view)]["findings"][feature]
            if max(abs(a - b) for a, b in zip(pixels, rendered, strict=True)) > 2.5:
                raise ValueError(
                    "Raw optical evidence does not agree with the mesh ray witness."
                )
        lamp_floor = floor_model(marked[3], shape[3])
        location = annotated_band(lamp_floor, marked[3], "active_column_tick", shape[3])
        if not location[0][0] < marked[3]["column_label"] < location[0][1]:
            raise ValueError(
                "The occupied base plate does not align with its numbered column."
            )
        before, after = marked[3]["peg_pixels"]
        for witness in (before, after, marked[3]["active_lens"]):
            mark(witness, 2.0, shape[3])

        survey = marked[4]
        site = tuple(
            overhead_axis(survey, "sight_start", dim, shape[4]) for dim in (0, 1)
        )
        waypoint = tuple(
            overhead_axis(survey, "sight_waypoint", dim, shape[4]) for dim in (0, 1)
        )
        mirror = overhead_axis(survey, "active_shoe_witness", 0, shape[4])
        viewed = pixel_angle(survey["sight_axis"], shape[4])
        horizontal = pixel_angle(survey["deck_axis"], shape[4])
        slope = (tan(viewed[0] - horizontal[1]), tan(viewed[1] - horizontal[0]))
        recovered = intersect_bearings(
            slope, offset, waypoint, site[0], mirror, shadow_y, location[0]
        )
        recovered.update(
            {
                "reflection_centroid_px": disk,
                "shadow_centroid_px": shadow,
                "shadow_row_m": list(shadow_y),
                "lamp_column_m": list(location[0]),
                "mirror_x_m": list(mirror),
                "sight_slope": list(slope),
                "sight_origin_m": [list(band) for band in site],
                "trays": tray_reads(marked[5], shape[5], "AB", 0)
                | tray_reads(marked[6], shape[6], "CD", 1),
            }
        )
        metrology[variant] = recovered

    return rows | {"metrology": metrology}
