"""Measure source constraints from the actual four reading-room captures."""

from dataclasses import dataclass
from itertools import product
from math import ceil, dist, floor
from statistics import mean
from pathlib import Path
from typing import Self

import numpy as np
from PIL import Image
from scipy.ndimage import find_objects, label

from spatial_benchmark.dataset.artifacts import sha
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.cases.case_017_reading_room.layout import (
    FILMS,
    FLOOR_STUDS,
    NATIVE_REFERENCE_INK,
    OPTIONS,
    RGB,
    SIZE,
    SOURCE,
    XY,
)
from spatial_benchmark.dataset.packets.originals import VARIANTS, original_images

BOX_PX = 2
UNIT = 2


@dataclass(frozen=True)
class Band:
    lo: float
    hi: float

    def __sub__(self: Self, other: Self) -> Self:
        return Band(self.lo - other.hi, self.hi - other.lo)


Box = tuple[Band, Band]


def scalar(value: float, pad: float = 0) -> Band:
    return Band(value - pad, value + pad)


def region(point: XY, padding: float = 0) -> Box:
    return scalar(point[0], padding), scalar(point[1], padding)


def vertices(*boxes: Box) -> np.ndarray:
    axes = [(band.lo, band.hi) for box in boxes for band in box]
    return np.asarray(list(product(*axes))).reshape(-1, len(boxes), 2)


def coordinate_envelope(values: np.ndarray) -> Box:
    return tuple(
        Band(float(lo) - 1e-9, float(hi) + 1e-9)
        for lo, hi in zip(values.min(0), values.max(0), strict=True)
    )


def cross(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    return a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]


def weight_samples(pixels: tuple[XY, XY, XY], point: Box, pad: float) -> np.ndarray:
    # With sign-definite denominator, the ratio of multi-affine determinants
    # reaches coordinate extrema at vertices of the independent pixel box.
    p0, p1, p2, target = vertices(
        *(region(pixel, pad) for pixel in pixels), point
    ).transpose(1, 0, 2)
    u, v, target = p1 - p0, p2 - p0, target - p0
    denominator = cross(u, v)
    assert np.all(denominator > 0) or np.all(denominator < 0)
    return np.column_stack((cross(target, v), cross(u, target))) / denominator[:, None]


def reconstruct(p0: Box, p1: Box, p2: Box, barycentric: Box) -> Box:
    src0, src1, src2, weights = vertices(p0, p1, p2, barycentric).transpose(1, 0, 2)
    a, b = weights[:, 0, None], weights[:, 1, None]
    return coordinate_envelope(src0 + (src1 - src0) * a + (src2 - src0) * b)


def rgb(path: Path) -> np.ndarray:
    with Image.open(path) as image:
        return np.asarray(image.convert("RGB"))


def mask(image: np.ndarray, color: RGB) -> np.ndarray:
    return np.max(np.abs(image.astype(np.int16) - color), axis=-1) <= 5


def centers(image: np.ndarray, color: RGB, count: int) -> list[XY]:
    parts, total = label(mask(image, color))
    results = []
    for idx, bounds in enumerate(find_objects(parts, max_label=total), start=1):
        if bounds is None or np.count_nonzero(parts[bounds] == idx) < 12:
            continue
        ys, xs = bounds
        results.append(((xs.start + xs.stop - 1) / 2, (ys.start + ys.stop - 1) / 2))
    if len(results) != count:
        raise ValueError(f"Expected {count} marks of {color}, found {results}.")
    return results


def bearing_corners(bolts: list[XY], strap: XY) -> tuple[XY, XY, XY]:
    nearer = sorted(bolts, key=lambda corner: dist(strap, corner))
    near, far = nearer[:2], nearer[2:]
    vx, vy = np.asarray(far).mean(0) - np.asarray(near).mean(0)
    u = np.asarray((-vy, vx))
    ll, lr = sorted(near, key=lambda point: point @ u)
    rl, rr = sorted(far, key=lambda point: point @ u)
    error = dist(rr, (lr[0] + rl[0] - ll[0], lr[1] + rl[1] - ll[1]))
    assert error < 3, error
    return ll, lr, rl


def runner_lines(image: np.ndarray) -> list[float]:
    axes = []
    for index in range(2):
        _, xs = np.where(mask(image, NATIVE_REFERENCE_INK[f"runner {index}"]))
        if len(xs) < 100:
            raise ValueError("A runner's visible face is missing.")
        axes.append(float(np.median(xs)))
    return axes


def unique_runner(x: float, axes: list[float], pad: float) -> tuple[int, float]:
    distances = sorted((abs(x - value), i) for i, value in enumerate(axes))
    (near, result), (far, _) = distances
    margin = far - near - 4 * pad
    assert margin > 0
    return result, margin


@dataclass(frozen=True)
class FloorChart:
    pixels: tuple[XY, XY, XY]
    exact_from_pixel: np.ndarray

    def project_nominal(self: Self, points: np.ndarray) -> np.ndarray:
        return np.column_stack((points, np.ones(len(points)))) @ self.exact_from_pixel

    def chart_box(self: Self, point: Box, pad: float) -> Box:
        reference = np.asarray([FLOOR_STUDS[i][0] for i in (0, 1, 3)])
        samples = weight_samples(self.pixels, point, pad)
        world = reference[0] + samples @ (reference[1:] - reference[0])
        return coordinate_envelope(world)


def make_chart(image: np.ndarray) -> FloorChart:
    points = [
        centers(image, NATIVE_REFERENCE_INK[f"stud {i}"], 1)[0]
        for i in range(len(FLOOR_STUDS))
    ]
    known = np.asarray([p for p, _ in FLOOR_STUDS])
    reference = tuple(points[i] for i in (0, 1, 3))
    affine = np.linalg.solve(
        np.column_stack((np.asarray(reference), np.ones(3))), known[[0, 1, 3]]
    )
    chart = FloorChart(reference, affine)
    held_out = chart.project_nominal(np.asarray(points[2:3]))
    assert dist(known[2], held_out[0]) < 12, (known[2], held_out)
    return chart


def find_panel(
    image: np.ndarray, chart: FloorChart, color: RGB, pad: float
) -> dict[str, Band]:
    pieces, _ = label(mask(image, color))
    populations = np.bincount(pieces.ravel())
    populations[0] = 0
    largest = int(np.argmax(populations))
    if populations[largest] < 1000:
        raise ValueError(
            "The colored rectangle is too small to establish all four edges."
        )
    hits = np.argwhere(pieces == largest)[:, ::-1]
    floor_locations = chart.project_nominal(hits)
    corners = tuple(
        tuple(hits[np.argmax(floor_locations @ direction)])
        for direction in (
            np.asarray((-1, -1)),
            np.asarray((-1, 1)),
            np.asarray((1, -1)),
            np.asarray((1, 1)),
        )
    )
    ll, ul, lr, ur = (chart.chart_box(region(corner, pad), pad) for corner in corners)
    return {
        "left": Band(min(ll[0].lo, ul[0].lo), max(ll[0].hi, ul[0].hi)),
        "right": Band(min(lr[0].lo, ur[0].lo), max(lr[0].hi, ur[0].hi)),
        "near": Band(min(ll[1].lo, lr[1].lo), max(ll[1].hi, lr[1].hi)),
        "far": Band(min(ul[1].lo, ur[1].lo), max(ul[1].hi, ur[1].hi)),
    }


def asset(image: np.ndarray, name: str, count: int) -> list[XY]:
    return centers(image, NATIVE_REFERENCE_INK[name], count)


def shift(band: Band, value: float) -> Band:
    return Band(band.lo + value, band.hi + value)


def reverse(band: Band) -> Band:
    return Band(-band.hi, -band.lo)


def magnitude(band: Band) -> Band:
    return band if band.lo > 0 else reverse(band)


def multiply(first: Band, second: Band) -> Band:
    values = [a * b for a, b in product((first.lo, first.hi), (second.lo, second.hi))]
    return Band(min(values), max(values))


def add(first: Band, second: Band) -> Band:
    return Band(first.lo + second.lo, first.hi + second.hi)


def outward(band: Band) -> list[int]:
    return [floor(UNIT * band.lo), ceil(UNIT * band.hi)]


def round_band(band: Band) -> Band:
    low, high = outward(band)
    return Band(low / UNIT, high / UNIT)


def adjudicate(target: Box, panel: dict[str, Band]) -> tuple[str, float]:
    x, y = target
    signed = [
        x - panel["left"],
        panel["right"] - x,
        y - panel["near"],
        panel["far"] - y,
    ]
    inside = min(band.lo for band in signed)
    if inside > 0:
        return "inside", inside

    outside = -min(band.hi for band in signed)
    if outside > 0:
        return "outside", outside
    return "unresolved", inside


def read(pictures: list[np.ndarray], rows: list[Record], pad: int = BOX_PX) -> Record:
    opened, transfer, parked, empty = pictures

    (toy,) = asset(opened, "toy fastener", 1)
    (handle,) = asset(opened, "strap", 1)
    start_bolts = bearing_corners(asset(opened, "bolt", 4), handle)
    fractions = coordinate_envelope(weight_samples(start_bolts, region(toy, pad), pad))

    (intake,) = asset(transfer, "strap", 1)
    branch, transfer_guard = unique_runner(intake[0], runner_lines(transfer), pad)
    park_bolts = asset(parked, "bolt", 8)
    axes = runner_lines(parked)
    selection = [
        (strap, guard)
        for strap in asset(parked, "strap", 2)
        for match, guard in (unique_runner(strap[0], axes, pad),)
        if match == branch
    ]
    ((strap, park_guard),) = selection
    frame = bearing_corners(sorted(park_bolts, key=lambda p: dist(strap, p))[:4], strap)

    park_chart = make_chart(parked)
    origin, right, back = (
        park_chart.chart_box(region(point, pad), pad) for point in frame
    )
    dx, dy = right[0] - origin[0], back[1] - origin[1]
    sign = 1 if dx.lo > 0 else -1
    if not (dx.lo > 0 and dy.lo > 0 or dx.hi < 0 and dy.hi < 0):
        raise ValueError("The signed chest axes do not agree.")
    center_px = tuple(mean(coords) for coords in zip(frame[1], frame[2], strict=True))
    center = tuple(
        round_band(band) for band in park_chart.chart_box(region(center_px, pad), pad)
    )
    offset = tuple(
        round_band(multiply(shift(fraction, -0.5), magnitude(span)))
        for fraction, span in zip(fractions, (dx, dy), strict=True)
    )
    target = tuple(
        add(c, part if sign == 1 else reverse(part))
        for c, part in zip(center, offset, strict=True)
    )

    blank_chart = make_chart(empty)
    panels = {
        key: {
            edge: round_band(band)
            for edge, band in find_panel(
                empty, blank_chart, NATIVE_REFERENCE_INK[f"panel {key}"], pad
            ).items()
        }
        for key in OPTIONS
    }
    result = {key: adjudicate(target, panel) for key, panel in panels.items()}
    verdict = [key for key, (decision, _) in result.items() if decision == "inside"]
    if len(verdict) != 1 or any(
        decision == "unresolved" for decision, _ in result.values()
    ):
        raise ValueError(
            f"Floor containment is unresolved with ±{pad}px marks: {result}."
        )
    return {
        "image_sha256": [row["sha256"] for row in rows],
        "branch": branch,
        "sign": sign,
        "offset_half_mm": [outward(band) for band in offset],
        "center_half_mm": [outward(band) for band in center],
        "target_half_mm": [outward(band) for band in target],
        "panel_edges_half_mm": {
            key: {name: outward(band) for name, band in panel.items()}
            for key, panel in panels.items()
        },
        "mark_radius_px": pad,
        "runner_separation_px": min(transfer_guard, park_guard),
        "option_status": {
            key: {"decision": decision, "margin_mm": margin}
            for key, (decision, margin) in result.items()
        },
        "measured_pixels": {
            "open_offsets": [list(point) for point in start_bolts],
            "toy": list(toy),
            "entering": list(intake),
            "parked": [list(point) for point in frame],
            "parked_floor": [list(point) for point in park_chart.pixels],
            "empty_floor": [list(point) for point in blank_chart.pixels],
        },
        "answer": verdict[0],
    }


def load(root: Path, row: Record, role: int) -> np.ndarray:
    path = root / row["path"]
    if sha(path.read_bytes()) != row["sha256"]:
        raise ValueError(f"Unexpected original bytes for {path}.")
    picture = rgb(path)
    if picture.shape != (FILMS[role].height, SIZE[0], 3):
        raise ValueError(f"Unexpected camera raster shape for {path}.")
    return picture


def compare(first: np.ndarray, second: np.ndarray, changed: bool) -> Record:
    delta = np.max(np.abs(first.astype(np.int16) - second), axis=2)
    peak, mean_delta = int(delta.max()), float(delta.mean())
    over = int(np.count_nonzero(delta > 8))
    if changed and over < 350:
        raise ValueError(
            f"An intervened observation has only {over} distinctive pixels."
        )
    if not changed and (peak > 8 or mean_delta > 0.20):
        raise ValueError(
            f"A retained observation has a visible control leak: {peak=} {mean_delta=} {over=}."
        )
    return {
        "pixel_exact": peak == 0,
        "peak_channel_delta": peak,
        "mean_max_delta": mean_delta,
        "pixels_over_eight": over,
    }


def source(root: Path, _geometry: Record, rendered: Record) -> Record:
    lookup = {(row["variant"], row["view"]): row for row in rendered["captures"]}
    originals = original_images(root)
    readings, photos = {}, {}
    for key in VARIANTS:
        rows = originals[key]
        if tuple(row["view"] for row in rows) != SOURCE:
            raise ValueError("The selected sources are out of order.")
        for role, selected in zip(SOURCE, rows, strict=True):
            row = lookup[key, role]
            if (row["path"], row["sha256"]) != (selected["path"], selected["sha256"]):
                raise ValueError("A selected image differs from the inspected capture.")
        pictures = [
            load(root, row, role) for role, row in zip(SOURCE, rows, strict=True)
        ]
        readings[key] = read(pictures, rows)
        photos[key] = pictures

    controls = {}
    for missing in SOURCE:
        key = f"omit_{missing}"
        rows = [lookup["base", 10 * missing + role] for role in SOURCE]
        pictures = [
            load(root, row, role) for role, row in zip(SOURCE, rows, strict=True)
        ]
        readings[key] = read(pictures, rows)
        controls[key] = {
            str(role): compare(a, b, role == missing)
            for role, a, b in zip(SOURCE, photos["base"], pictures, strict=True)
        }
    return {
        "readings": readings,
        "omission_controls": controls,
        "base_plus_one_pixel": read(photos["base"], originals["base"], BOX_PX + 1),
        "assumptions": [
            "The visible duck and clipped organizer preserve the local base center.",
            "The transfer and parked runner fabrics match by their visible patterns.",
            "The two overhead room photos register through fixed non-collinear floor inlays.",
            "The two parked chests share the floor axes and the strap fixes the signed heading.",
        ],
    }
