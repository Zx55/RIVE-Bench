"""Read the panel, support row and pavers from their bound native RGBs."""

from itertools import product
from math import ceil, floor
from pathlib import Path

import numpy as np
from numpy.typing import NDArray
from PIL import Image
from scipy.ndimage import find_objects, label

from spatial_benchmark.dataset.artifacts import sha
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.cases.case_028_reed_patio.layout import (
    AXIS_PLAY,
    EXPECTED,
    FILMS,
    OPTIONS,
    ROW,
    SIZE,
    SOURCE,
    TILE,
)
from spatial_benchmark.dataset.packets.originals import original_images

RGB = NDArray[np.uint8]
Mask = NDArray[np.bool_]
Band = tuple[float, float]
MARK_PAD_PX = 2.0
EXPOSED_PATCH_PAD_PX = 22.0
WITNESS_LOCATORS = (
    [
        (374, 1075),
        (523, 1027),
        (645, 987),
        (747, 954),
        (833, 926),
        (907, 902),
        (972, 881),
        (1028, 863),
        (1077, 847),
    ],
    [
        (422, 847),
        (472, 863),
        (528, 881),
        (593, 902),
        (669, 926),
        (753, 954),
        (855, 987),
        (977, 1027),
        (1126, 1075),
    ],
)


def load(root: Path, record: Record) -> RGB:
    image = root / record["path"]
    if not image.is_file() or sha(image.read_bytes()) != record["sha256"]:
        raise ValueError(f"Changed original image bytes at {image}.")
    with Image.open(image) as original:
        if original.size != SIZE:
            raise ValueError(f"Unexpected native camera size for {image}.")
        return np.asarray(original.convert("RGB"), dtype=np.uint8)


def row_studs(rgb: RGB, role: int) -> list[list[float]]:
    points = []
    for x, y in WITNESS_LOCATORS[role - 1]:
        patch = rgb[y - 15 : y + 16, x - 14 : x + 15].astype(np.int16)
        red, green, blue = patch.transpose(2, 0, 1)
        mask = (
            (red < 94)
            & (green >= 145)
            & (blue >= 134)
            & (green - red > 55)
            & (abs(green - blue) < 23)
        )
        yy, xx = np.where(mask)
        if len(xx) < 19:
            raise ValueError(f"Unclear turquoise floor stud near {(x, y)}.")
        points.append(
            [float(xx.mean()) + x - 14 + 0.5, float(yy.mean()) + y - 15 + 0.5]
        )
    return points


def inverse_row(marks: tuple[Band, Band, Band], reading: Band) -> Band:
    a, b, c = marks
    if not (a[1] < b[0] < b[1] < c[0] and a[1] < reading[0] <= reading[1] < c[0]):
        raise ValueError("Projective row bounds do not have positive denominators.")
    positions = []
    for left, middle, right, point in product(a, b, c, reading):
        u = (point - left) * (right - middle)
        v = (right - point) * (middle - left)
        positions.append(8 * u / (u + v))
    return min(positions), max(positions)


def interval(point: float, p: float) -> Band:
    return point - p, point + p


def snap(band: Band) -> list[int]:
    return [floor(1000 * band[0]), ceil(1000 * band[1])]


def panel_edge(rgb: RGB, role: int) -> float:
    across = np.median(rgb[434:698], axis=0)
    red, green, blue = across.T
    x0, x1 = ((710, 845), (600, 735))[role - 1]
    brown = (red < 159) & (green < 125) & (red - green > 10) & (green - blue > 5)
    coordinates = np.flatnonzero(brown[x0:x1]) + x0
    if len(coordinates) < 37:
        raise ValueError(
            f"Panel edge no longer separates from the rear wall in role {role}."
        )
    return float(coordinates[0] if role == 1 else coordinates[-1]) + 0.5


def yellow_pixels(rgb: RGB) -> tuple[NDArray[np.intp], NDArray[np.intp]]:
    red, green, blue = rgb.astype(np.int16).transpose(2, 0, 1)
    return np.where(
        (red >= 182)
        & (green >= 138)
        & (blue <= 105)
        & (green - blue >= 57)
        & (red - blue >= 84)
    )


def row_read(rgb: RGB, role: int, p: float) -> Record:
    points = row_studs(rgb, role)
    anchors = tuple(interval(points[i][0], p) for i in (0, 4, 8))
    held_out = {}
    for i in (1, 2, 3, 5, 6, 7):
        fit = inverse_row(anchors, interval(points[i][0], p))
        if i < fit[0] or i > fit[1]:
            raise ValueError(
                "Visible ground references disagree with the signed square row."
            )
        held_out[str(i)] = snap(fit)

    edge = panel_edge(rgb, role)
    pixels_y, pixels_x = yellow_pixels(rgb)
    count = len(pixels_x)
    features = {
        "row_centers_px": points,
        "held_out_floor_grid_x_millitiles": held_out,
        "screen_edge_u_px": edge,
        "yellow_pixels": count,
    }
    if count:
        if count < 400:
            raise ValueError(
                "A possible flower glint does not support positive identity."
            )
        center = float(pixels_x.mean()) + 0.5
        projection = inverse_row(anchors, interval(center, p + 3))
        cx, cy, _ = FILMS[role - 1].eye
        possible_centers = [
            cx + (value - cx) * (depth - cy) / (ROW - cy)
            for value, depth in product(projection, (ROW - 0.061, ROW + 0.024))
        ]
        return features | {
            "role_band_millitiles": snap(
                (min(possible_centers) - AXIS_PLAY, max(possible_centers) + AXIS_PLAY)
            ),
            "positive_bloom_px": [center, float(pixels_y.mean()) + 0.5],
        }

    signed = -EXPOSED_PATCH_PAD_PX if role == 1 else EXPOSED_PATCH_PAD_PX
    lo, hi = inverse_row(anchors, interval(edge + signed, p))
    bound = (lo - AXIS_PLAY, 8.0) if role == 1 else (0.0, hi + AXIS_PLAY)
    return features | {
        "role_band_millitiles": snap(bound),
        "absence_axis_and_shape_pad_px": EXPOSED_PATCH_PAD_PX,
    }


def stripe_center(rgb: RGB, teal: bool) -> float:
    lo, hi = (135, 204) if teal else (1287, 1372)
    patch = np.median(rgb[225:510, lo:hi], axis=0)
    r, g, b = patch.T
    found = (
        (r < 134) & (g - r > 20) & (b - r > 12)
        if teal
        else (r < 219) & (r - g > 17) & (r - b > 32)
    )
    columns = np.flatnonzero(found) + lo
    if not 5 <= len(columns) <= 15:
        raise ValueError(f"Could not separate the straight color strip at {lo}:{hi}.")
    return float(columns.mean()) + 0.5


def paver_read(rgb: RGB, order: str, p: float) -> Record:
    red, green, blue = rgb[584:709].astype(np.int16).transpose(2, 0, 1)
    pad = (
        (red < 95)
        & (green > 63)
        & (green < 126)
        & (blue > 64)
        & (abs(blue - green) < 16)
        & (green - red > 15)
    )
    labels, _ = label(pad)
    points = []
    for i, rect in enumerate(find_objects(labels), 1):
        a, b = rect
        gy, gx = np.where(labels[rect] == i)
        if len(gx) >= 3400:
            points.append(
                [
                    float(gx.mean()) + b.start + 0.5,
                    float(gy.mean()) + a.start + 584 + 0.5,
                ]
            )
    points.sort()
    if len(points) != 4 or max(x[1] for x in points) - min(x[1] for x in points) > 2.0:
        raise ValueError(
            f"Four independently visible pavers are required in one common row: {points}."
        )
    a0, a1 = interval(stripe_center(rgb, True), p)
    b0, b1 = interval(stripe_center(rgb, False), p)
    result = {}
    for letter, xy in zip(order, points, strict=True):
        x0, x1 = interval(xy[0], p)
        result[letter] = snap((8 * (x0 - a1) / (b1 - a0), 8 * (x1 - a0) / (b0 - a1)))
    return {
        "lettered_centers_px": dict(zip(order, points, strict=True)),
        "column_bands_millitiles": {answer: result[answer] for answer in OPTIONS},
        "strip_px": [float((a0 + a1) / 2), float((b0 + b1) / 2)],
        "letter_annotation": "Upright pad letter transcriptions reviewed on the selected RGB.",
    }


def verdict(band: list[int], pads: Record) -> tuple[str, Record]:
    rows = {}
    for pick, (a, b) in pads.items():
        margins = {}
        for other, (lo, hi) in pads.items():
            if other == pick:
                continue
            if b < lo:
                margin = a + lo - 2 * band[1]
            elif hi < a:
                margin = 2 * band[0] - b - hi
            else:
                raise ValueError("Too much uncertainty or duplicated paver center.")
            margins[other] = margin
        rows[pick] = margins
    answers = [pick for pick, m in rows.items() if min(m.values()) > 0]
    if len(answers) != 1:
        raise ValueError(
            f"Source no longer establishes a unique nearest choice: {band}, {rows}."
        )
    answer = answers[0]
    return answer, {
        "pair_midpoint_margin_mm": TILE / 2 * min(rows[answer].values()),
        "per_candidate_signed_twice_millitile_margin": rows,
    }


def read(frames: list[RGB], order: str, p: float) -> Record:
    left, right = (row_read(rgb, i, p) for i, rgb in enumerate(frames[:2], 1))
    bands = [row["role_band_millitiles"] for row in (left, right)]
    x = [max(b[0] for b in bands), min(b[1] for b in bands)]
    if x[0] > x[1]:
        raise ValueError("The two source observations admit no support position.")
    pads = paver_read(frames[2], order, p)
    answer, support = verdict(x, pads["column_bands_millitiles"])
    return {
        "oblique": [left, right],
        "pavers": pads,
        "x_millitiles": x,
        "answer": answer,
        "pixel_pad": p,
    } | support


def comparison(a: RGB, b: RGB, changed: bool) -> Record:
    delta = np.max(np.abs(a.astype(np.int16) - b), axis=-1)
    peak, mean, above = int(delta.max()), float(delta.mean()), int((delta > 9).sum())
    if changed and above < 600:
        raise ValueError("The withheld image has insufficient visible change.")
    if not changed and (peak > 10 or mean > 0.12 or above > 10):
        raise ValueError(
            f"An omission change leaks into a retained capture: peak={peak}, mean={mean}."
        )
    yy, xx = np.where(delta > 9)
    return {
        "peak_rgb_level": peak,
        "mean_max_channel_level": mean,
        "pixels_above_nine": above,
        "rgb_exact": peak == 0,
        "bounds_above_nine": [
            int(xx.min()),
            int(yy.min()),
            int(xx.max()),
            int(yy.max()),
        ]
        if above
        else [],
    }


def resized_witness(rgb: RGB) -> Record:
    aspect = SIZE[1] / SIZE[0]
    resized = np.asarray(
        Image.fromarray(rgb).resize(
            (768, round(768 * aspect)), Image.Resampling.LANCZOS
        ),
        dtype=np.uint8,
    )
    ys, xs = yellow_pixels(resized)
    return {
        "yellow_px_at_width_768": len(xs),
        "bounds_xyxy": [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]
        if len(xs)
        else [],
    }


def retained_reading_shift(variant: Record, base: Record, role: int) -> float:
    if role < 3:
        a, b = (row["oblique"][role - 1] for row in (variant, base))
        return max(
            abs(a["screen_edge_u_px"] - b["screen_edge_u_px"]),
            float(
                np.max(
                    np.abs(
                        np.asarray(a["row_centers_px"])
                        - np.asarray(b["row_centers_px"])
                    )
                )
            ),
        )
    if (
        variant["pavers"]["column_bands_millitiles"]
        != base["pavers"]["column_bands_millitiles"]
    ):
        values = [
            np.asarray(list(row["pavers"]["lettered_centers_px"].values()))
            for row in (variant, base)
        ]
        return float(np.max(np.abs(values[0] - values[1])))
    return 0.0


def source(root: Path, _geometry: Record, world: Record) -> Record:
    indexed = {(cap["variant"], cap["view"]): cap for cap in world["captures"]}
    packets = original_images(root)
    for name, records in packets.items():
        if [im["view"] for im in records] != list(SOURCE) or any(
            im["sha256"] != indexed[name, im["view"]]["sha256"] for im in records
        ):
            raise ValueError(f"Reordered or unbound native originals for {name}.")
    for group in (2, 3):
        packets[f"omit_{group}"] = [indexed["base", 10 * group + i] for i in SOURCE]
    omissions = {
        str(group): [indexed["base", 10 * group + i] for i in SOURCE]
        for group in (1, 2, 3)
    }
    pixels = {
        name: [load(root, r) for r in records] for name, records in packets.items()
    }
    inspected = {}
    for name, images in pixels.items():
        order = "CBDA" if name == "omit_3" else "DBCA"
        row = read(images, order, MARK_PAD_PX)
        expected_key = "omit_1" if name == "twin" else name
        if row["answer"] != EXPECTED[expected_key]:
            raise ValueError(f"Raw labels disagree in {name}: {row}.")
        inspected[name] = row | {
            "source_image_hashes": [r["sha256"] for r in packets[name]]
        }

    controls = {}
    for which, records in omissions.items():
        decoded = [load(root, r) for r in records]
        expected = pixels["twin" if which == "1" else f"omit_{which}"]
        if any(
            np.max(np.abs(a.astype(np.int16) - b)) > 1
            for a, b in zip(decoded, expected, strict=True)
        ):
            raise ValueError("An omission refers to differently rendered geometry.")
        readings = read(decoded, "CBDA" if which == "3" else "DBCA", MARK_PAD_PX)
        controls[which] = []
        for i, (a, b) in enumerate(zip(pixels["base"], decoded, strict=True), 1):
            changed = i == int(which)
            model = comparison(a, b, changed)
            if not changed:
                shift = retained_reading_shift(readings, inspected["base"], i)
                if shift > 1:
                    raise ValueError(
                        "A retained panel, pad or floor mark moved under the comparison."
                    )
                model["maximum_retained_reading_shift_px"] = shift
            controls[which].append(model)

    stress = {}
    for role in (1, 2):
        record = indexed["base", 40 + role]
        witness = resized_witness(load(root, record))
        base = resized_witness(pixels["base"][role - 1])
        alternate = resized_witness(pixels["twin" if role == 1 else "omit_2"][role - 1])
        if (
            min(witness["yellow_px_at_width_768"], alternate["yellow_px_at_width_768"])
            < 100
            or base["yellow_px_at_width_768"]
        ):
            raise ValueError(
                "A view does not distinguish a clearly exposed sunflower head from absence."
            )
        stress[str(role)] = {
            "threshold_adjacent": witness,
            "missing_role_positive": alternate,
            "base_negative": base,
            "sha256": record["sha256"],
        }
    return {
        "status": "conditional",
        "base": inspected["base"],
        "twin": inspected["twin"],
        "readings": inspected,
        "omissions": controls,
        "boundary_visibility": stress,
        "sensitivity_base": read(pixels["base"], "DBCA", 3.0),
    }
