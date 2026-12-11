"""Recover the circle and rectangular footprints from bounded native image marks."""

from fractions import Fraction
from math import ceil, floor
from pathlib import Path

import numpy as np
from PIL import Image

from spatial_benchmark.dataset.artifacts import read_json, sha
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.packets.originals import image_path, original_images

from ..layout import CORE, STATES, circle, radial_span, tables

Band = tuple[Fraction, Fraction]
TABLE_AREAS = {
    "A": (598, 533, 747, 624),
    "B": (604, 738, 746, 845),
    "C": (1068, 503, 1190, 603),
    "D": (199, 494, 337, 602),
}
STUD_PATCH = (547, 449, 608, 488)
SOCKET_PATCH = (610, 438, 708, 621)
SLOPE = (Fraction(-6, 1000), Fraction(6, 1000))


def image(path: Path) -> np.ndarray:
    with Image.open(path) as picture:
        return np.array(picture.convert("RGB"), dtype=np.int16)


def amber(rgb: np.ndarray) -> np.ndarray:
    red, green, blue = rgb.transpose(2, 0, 1)
    return (red > green + 15) & (green > blue + 16) & (red > 55)


def observed_socket(rgb: np.ndarray) -> tuple[int, int]:
    left, top, right, bottom = SOCKET_PATCH
    y, x = np.where(amber(rgb[top:bottom, left:right]))
    if len(y) < 85:
        raise ValueError("The round socket is missing in the source photograph.")
    return int(np.median(x)) + left, int(np.median(y)) + top


def rect_mask(crop: np.ndarray, option: str) -> np.ndarray:
    red, green, blue = crop.transpose(2, 0, 1)
    if option == "A":
        return (green > red + 31) & (blue > red + 25)
    if option == "B":
        return (red > green + 30) & (red > blue + 34) & (green < 120)
    if option == "C":
        return (red > green + 15) & (green > blue + 32)
    return (blue > green + 25) & (green > red + 18)


def table_pixel_box(img: np.ndarray, option: str) -> list[int]:
    x0, y0, x1, y1 = TABLE_AREAS[option]
    rows, columns = np.where(rect_mask(img[y0:y1, x0:x1], option))
    if len(rows) < 3100:
        raise ValueError(
            f"Table {option} does not have a distinct rectangular color patch."
        )
    return [
        x0 + int(columns.min()),
        x0 + int(columns.max()) + 1,
        y0 + int(rows.min()),
        y0 + int(rows.max()) + 1,
    ]


def bands(value: int, padding: int = 0) -> Band:
    return Fraction(value - padding), Fraction(value + padding)


def plus(a: Band, b: Band) -> Band:
    return a[0] + b[0], a[1] + b[1]


def minus(a: Band, b: Band) -> Band:
    return a[0] - b[1], a[1] - b[0]


def multiply(a: Band, b: Band) -> Band:
    pairs = [x * y for x in a for y in b]
    return min(pairs), max(pairs)


def square(a: Band) -> Band:
    p, q = a[0] ** 2, a[1] ** 2
    return (Fraction(0) if a[0] <= 0 <= a[1] else min(p, q), max(p, q))


def divide(a: Band, b: Band) -> Band:
    if b[0] <= 0:
        raise ValueError("Circle center interval crosses the parallel case.")
    return multiply(a, (1 / b[1], 1 / b[0]))


def rounded(span: Band) -> list[int]:
    return [floor(span[0]), ceil(span[1])]


def circle_bands(socket_row: int) -> tuple[Band, Band, Band, Band]:
    stud_x, stud_y = bands(-3000, 12), bands(0, 12)
    qx, qy = bands(0, 12), bands(socket_row, 12)
    delta_x, delta_y = minus(qx, stud_x), minus(qy, stud_y)
    numerator = plus(square(delta_x), square(delta_y))
    denominator = multiply(bands(2), plus(delta_x, multiply(SLOPE, delta_y)))
    displacement = divide(numerator, denominator)
    y_displacement = multiply(displacement, SLOPE)
    return (
        plus(stud_x, displacement),
        plus(stud_y, y_displacement),
        plus(square(displacement), square(y_displacement)),
        displacement,
    )


def measured_corners(pixel_bounds: list[int]) -> list[Band]:
    # The orthogonal paving joints supply the origin and a 1-unit row spacing.
    scale = Fraction(12400, 1060)
    x0, x1, y0, y1 = pixel_bounds
    return [
        multiply(bands(p, 2), (scale, scale))
        for p in (x0 - 675, x1 - 675, 530 - y1, 530 - y0)
    ]


def distance_limits(left: Band, right: Band, center: Band) -> tuple[Band, Band]:
    min_left = minus(left, center)
    min_right = minus(center, right)
    near = (
        max(0, min_left[0], min_right[0]),
        max(0, min_left[1], min_right[1]),
    )
    # At either edge, its unsigned distance is a lower bound on the farthest.
    left_distance = square(minus(left, center))
    right_distance = square(minus(right, center))
    far = (
        max(left_distance[0], right_distance[0]),
        max(left_distance[1], right_distance[1]),
    )
    return square(near), far


def option_bands(
    corners: list[Band], center_x: Band, center_y: Band
) -> tuple[Band, Band]:
    west, east, south, north = corners
    near_x, far_x = distance_limits(west, east, center_x)
    near_y, far_y = distance_limits(south, north, center_y)
    return plus(near_x, near_y), plus(far_x, far_y)


def power_at_corner(x: Band, y: Band, move: Band) -> Band:
    offset_x = minus(x, bands(-3000, 12))
    offset_y = minus(y, bands(0, 12))
    distance = plus(square(offset_x), square(offset_y))
    normal_dot = plus(offset_x, multiply(SLOPE, offset_y))
    correction = multiply(bands(2), multiply(move, normal_dot))
    return minus(distance, correction)


def at_farthest(corners: list[Band], move: Band) -> Band:
    west, east, south, north = corners
    examined = [
        power_at_corner(x, y, move) for x in (west, east) for y in (south, north)
    ]
    return max(span[0] for span in examined), max(span[1] for span in examined)


def verdict(near: Band, far: Band) -> str:
    if far[1] < 0:
        return "insideOfBands"
    if near[0] > 0:
        return "outsideOfBands"
    if near[1] < 0 < far[0]:
        return "crossingOfBands"
    raise ValueError(f"Source footprint margin is ambiguous: {near=}, {far=}.")


def source(root: Path, layout: Record, world: Record) -> Record:
    marks = read_json(root / "observations.json")
    if marks["sha256"] != sha((root / "inputs.json").read_bytes()):
        raise ValueError("The native pixel readings need the selected image hashes.")
    capture = {(c["variant"], c["view"]): c for c in world["captures"]}
    measured = {}
    for variant, originals in original_images(root).items():
        if [i["view"] for i in originals] != list(CORE):
            raise ValueError("Keep the two covered clues and the plan in source order.")
        photographs = {i["view"]: image(image_path(root, i["path"])) for i in originals}
        x0, y0, x1, y1 = STUD_PATCH
        brass_source = photographs[1][y0:y1, x0:x1]
        if np.count_nonzero(amber(brass_source)) < 180:
            raise ValueError("The mounted bracket stud has no resolved brass witness.")
        socket_x, socket_y = observed_socket(photographs[2])
        if abs(socket_x - 660) > 12:
            raise ValueError("The socket is not on the registered long joint.")
        if 461 <= socket_y <= 493:
            row = 3000
        elif 577 <= socket_y <= 615:
            row = 4000
        else:
            raise ValueError("The socket is not on either photographed pavement row.")
        native_y = layout["states"][variant]["socket_mm"][1]
        if row != native_y:
            raise ValueError(
                "The photographed socket center disagrees with its actual row."
            )
        center_x, center_y, radius_squared, move = circle_bands(row)
        cx, cy, r2 = circle(STATES[variant])
        true_x = cx * 1000
        true_y = cy * 1000
        if not (
            center_x[0] <= true_x <= center_x[1]
            and center_y[0] <= true_y <= center_y[1]
            and radius_squared[0] <= r2 * 1_000_000 <= radius_squared[1]
        ):
            raise ValueError("The native circle is outside the bound source model.")

        options = {}
        for table in tables(STATES[variant]):
            label = table.letter
            footprint_px = table_pixel_box(photographs[3], label)
            corners = measured_corners(footprint_px)
            coords = layout["states"][variant]["tables_mm"][label]
            if not all(
                a <= actual <= b for (a, b), actual in zip(corners, coords, strict=True)
            ):
                raise ValueError(
                    f"The native table {label} exceeds its RGB corner envelope."
                )
            near, far = option_bands(corners, center_x, center_y)
            actual_near, actual_far = radial_span(table, cx, cy)
            if not (
                near[0] <= actual_near * 1_000_000 <= near[1]
                and far[0] <= actual_far * 1_000_000 <= far[1]
            ):
                raise ValueError(
                    "The projected radial interval misses the rendered footprint."
                )
            near_power = minus(near, radius_squared)
            simple_far = minus(far, radius_squared)
            corner_far = at_farthest(corners, move)
            far_power = (
                max(simple_far[0], corner_far[0]),
                min(simple_far[1], corner_far[1]),
            )
            true_near = (actual_near - r2) * 1_000_000
            true_far = (actual_far - r2) * 1_000_000
            if not (
                near_power[0] <= true_near <= near_power[1]
                and far_power[0] <= true_far <= far_power[1]
            ):
                raise ValueError(
                    "A signed footprint envelope excludes the native world."
                )
            options[label] = {
                "near": rounded(near_power),
                "far": rounded(far_power),
                "tactic": verdict(near_power, far_power),
                "read_pixels": footprint_px,
                "true_near": round(true_near),
                "true_far": round(true_far),
            }
        answer = "".join(
            k for k, r in options.items() if r["tactic"] != "crossingOfBands"
        )
        if answer != layout["states"][variant]["answer"]:
            raise ValueError(
                "The verified nominal circle and source-supported answer differ."
            )
        measured[variant] = {
            "answer": answer,
            "normalized_circle_center_mm": [rounded(center_x), rounded(center_y)],
            "radius_squared_mm2": rounded(radius_squared),
            "true_radius_squared": round(r2 * 1_000_000),
            "options": options,
            "socket_pixel": [socket_x, socket_y],
            "visibility": [
                capture[variant, 1]["stud"]["pixel"],
                capture[variant, 2]["socket"]["pixel"],
            ],
        }
    return {"variants": measured, "annotations": marks}


def annotations(path: Path) -> Record:
    return {
        "sha256": sha(path.read_bytes()),
        "bracket": (
            "Native gold stud patch. The bolt centers and steel edges follow the long gray paver "
            "joint. The stud is at the crossing of that line and the pale transverse seam."
        ),
        "socket": (
            "The socket marks the center of the longitudinal dark seam. In the main packet it lies "
            "at the pale cross seam, and in the twin it lies on the next gray joint toward the camera."
        ),
        "plan": (
            "Orthogonal paving cross-seams register the two mounting points. Four separate "
            "color-edge rectangles bound all tabletop footprints in the same plane."
        ),
    }
