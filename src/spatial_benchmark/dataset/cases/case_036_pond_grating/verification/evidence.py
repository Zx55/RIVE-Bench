"""Measure the wet original, separate staff charts and actual grating apertures."""

from dataclasses import dataclass
from fractions import Fraction
from itertools import product
from json import dumps, loads
from math import ceil, floor, isqrt, sqrt
from pathlib import Path
from statistics import mean
from typing import Self

import numpy as np
from numpy.typing import NDArray
from PIL import Image
from scipy.ndimage import find_objects, label

from spatial_benchmark.dataset.artifacts import sha
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.cases.case_036_pond_grating.layout import (
    EXPECTED,
    INDEX_BAND,
    SIZE,
    SOURCE,
    SQUARE,
)
from spatial_benchmark.dataset.packets.originals import original_images

RGB = NDArray[np.uint8]
Mask = NDArray[np.bool_]
Point = tuple[float, float]
PADDING = 2.0
OPT_SCALE = 1_000_000
POS_SCALE = 10_000


@dataclass(frozen=True, slots=True)
class Band:
    low: float
    high: float

    @classmethod
    def around(cls: type[Self], at: float, error: float) -> Self:
        return cls(at - error, at + error)

    def subtract(self: Self, other: Self) -> Self:
        return type(self)(self.low - other.high, self.high - other.low)

    def add(self: Self, other: Self) -> Self:
        return type(self)(self.low + other.low, self.high + other.high)

    def multiply_positive(self: Self, other: Self) -> Self:
        if min(self.low, other.low) < 0:
            raise ValueError("Expected positive physical distances or slope.")
        return type(self)(self.low * other.low, self.high * other.high)

    def divide_positive(self: Self, other: Self) -> Self:
        if self.low < 0 or other.low <= 0:
            raise ValueError("Expected a positive calibration denominator.")
        return type(self)(self.low / other.high, self.high / other.low)

    def snap(self: Self, scale: int) -> list[int]:
        return [floor(self.low * scale), ceil(self.high * scale)]


def coordinate(start: Band, end: Band, value: Band, centered: bool = False) -> Band:
    if end.low <= start.high:
        raise ValueError("Reference square has no positive extent at this uncertainty.")
    candidates = []
    for lo, hi, feature in product(
        (start.low, start.high), (end.low, end.high), (value.low, value.high)
    ):
        zero = (lo + hi) / 2 if centered else lo
        candidates.append(SQUARE * (feature - zero) / (hi - lo))
    return Band(min(candidates), max(candidates))


@dataclass(frozen=True, slots=True)
class Square:
    left: Band
    right: Band
    upper: Band
    lower: Band

    def point(self: Self, point: Point, error: float) -> tuple[Band, Band]:
        return (
            coordinate(self.left, self.right, Band.around(point[0], error)),
            coordinate(self.upper, self.lower, Band.around(point[1], error), True),
        )

    def cosine(self: Self) -> Band:
        return self.right.subtract(self.left).divide_positive(
            self.lower.subtract(self.upper)
        )


def load(root: Path, row: Record) -> RGB:
    file = root / row["path"]
    if not file.is_file() or sha(file.read_bytes()) != row["sha256"]:
        raise ValueError(f"Original digest mismatch for {file}.")
    with Image.open(file) as image:
        if image.size != SIZE:
            raise ValueError(f"Unexpected native crop for {file}.")
        return np.asarray(image.convert("RGB"), dtype=np.uint8)


def channels(
    image: RGB,
) -> tuple[NDArray[np.int16], NDArray[np.int16], NDArray[np.int16]]:
    r, g, b = image.astype(np.int16).transpose(2, 0, 1)
    return r, g, b


def components(
    mask: Mask, min_count: int
) -> list[tuple[Point, tuple[int, int, int, int], int]]:
    labelled, _ = label(mask)
    groups = []
    for i, rect in enumerate(find_objects(labelled), 1):
        if rect is None:
            continue
        yy, xx = np.where(labelled[rect] == i)
        if len(xx) < min_count:
            continue
        a, b = rect
        groups.append(
            (
                (float(xx.mean() + b.start + 0.5), float(yy.mean() + a.start + 0.5)),
                (b.start, a.start, b.stop, a.stop),
                len(xx),
            )
        )
    return groups


def center(mask: Mask, minimum: int = 70) -> Point:
    yy, xx = np.where(mask)
    if len(xx) < minimum:
        raise ValueError("A required surface or mechanical color mark is unreadable.")
    return float(xx.mean()) + 0.5, float(yy.mean()) + 0.5


def yellow(rgb: RGB) -> Mask:
    r, g, b = channels(rgb)
    return (r >= 177) & (g >= 140) & (b <= 98) & (r - b > 100) & (g - b > 74)


def read_square(rgb: RGB, p: float) -> tuple[Square, list[Point]]:
    r, g, b = channels(rgb)
    dots = (r > 155) & (g < 87) & (b < 108) & (r - g > 78) & (b - g > 9)
    markers = sorted((xy for xy, _, _ in components(dots, 90)), key=lambda xy: xy[1])
    if len(markers) != 4:
        raise ValueError(f"The red survey square has {len(markers)} mark components.")
    top = sorted(markers[:2])
    bottom = sorted(markers[2:])
    for a, b, axis in (
        (top[0], bottom[0], 0),
        (top[1], bottom[1], 0),
        (top[0], top[1], 1),
        (bottom[0], bottom[1], 1),
    ):
        if abs(a[axis] - b[axis]) > 1.2:
            raise ValueError(
                "The four marks do not support an axis-aligned rectilinear survey."
            )
    return Square(
        Band.around(mean([top[0][0], bottom[0][0]]), p),
        Band.around(mean([top[1][0], bottom[1][0]]), p),
        Band.around(mean([xy[1] for xy in top]), p),
        Band.around(mean([xy[1] for xy in bottom]), p),
    ), top + bottom


def read_wet(rgb: RGB, p: float) -> tuple[Band, Band, Band, Record]:
    square, marks = read_square(rgb, p)
    pixels = yellow(rgb)
    disk = center(pixels, minimum=300)
    x, y = square.point(disk, p)
    return (
        x,
        y,
        square.cosine(),
        {
            "red_square_centers_px": marks,
            "visible_ring_center_px": disk,
            "ring_pixel_count": int(pixels.sum()),
        },
    )


def ruler_ends(rgb: RGB, horizontal: bool) -> list[Point]:
    r, g, b = channels(rgb)
    violet = (r > 62) & (r < 104) & (g < 80) & (b > r + 16) & (r > g + 11) & (b < 158)
    dim = 1 if horizontal else 0
    groups = components(violet, 4 if horizontal else 20)
    longest = sorted(
        groups, key=lambda row: row[1][dim + 2] - row[1][dim], reverse=True
    )
    if len(groups) < 10:
        raise ValueError("Too few visible staff tick witnesses.")
    spans = [row[1][dim + 2] - row[1][dim] for row in longest[:3]]
    if spans[1] - spans[2] < 13:
        raise ValueError(
            "The two endpoint ticks are no longer independently distinguishable."
        )
    axis = int(not horizontal)
    return sorted((row[0] for row in longest[:2]), key=lambda xy: xy[axis])


def physical_span(ends: list[Point], ruler: list[Point], p: float, axis: int) -> Band:
    span = Band.around(ends[1][axis] - ends[0][axis], 2 * p)
    scale = Band.around(ruler[1][axis] - ruler[0][axis], 2 * p)
    return span.divide_positive(scale)


def depth_read(rgb: RGB, p: float) -> tuple[Band, Record]:
    r, g, b = channels(rgb)
    waterline = center((r < 100) & (g > 102) & (b > 186) & (b - r > 105) & (b - g > 45))
    floorline = center((r > 158) & (g < 108) & (b < 73) & (r - g > 65) & (g - b > 25))
    ends = [waterline, floorline]
    tick = ruler_ends(rgb, False)
    return physical_span(ends, tick, p, 1), {
        "water_and_floor_mark_px": ends,
        "one_metre_ticks_px": tick,
    }


def rail_read(rgb: RGB, p: float) -> tuple[Band, Record]:
    r, g, b = channels(rgb)
    park = center((r < 89) & (g > 131) & (g - r > 87) & (g - b > 42) & (b > 73))
    work = center((r > 210) & (g > 93) & (g < 151) & (b < 82) & (r - g > 76))
    stops = [park, work]
    tick = ruler_ends(rgb, True)
    return physical_span(stops, tick, p, 0), {
        "park_and_service_stop_px": stops,
        "one_metre_ticks_px": tick,
    }


def read_hatches(rgb: RGB, order: str, p: float) -> tuple[Record, Record]:
    square, marks = read_square(rgb, p)
    r, g, b = channels(rgb)
    screen = (abs(r - 42) <= 2) & (abs(g - 67) <= 2) & (abs(b - 73) <= 2)
    candidates = []
    for _, (x0, y0, x1, y1), count in components(screen, 4000):
        w, h = x1 - x0, y1 - y0
        if 45 < w < 175 and 90 < h < 195 and count > 0.9 * w * h:
            candidates.append((x0, y0, x1, y1))
    if len(candidates) != 4:
        raise ValueError(f"Four physical openings could not be read: {candidates}.")
    openings = {}
    raw = {}
    for name, rect in zip(order, sorted(candidates), strict=True):
        x0, y0, x1, y1 = rect
        left, near = square.point((x0, y0), p)
        right, far = square.point((x1, y1), p)
        openings[name] = (left, right, near, far)
        raw[name] = rect
    return openings, {
        "red_square_centers_px": marks,
        "aperture_bounds_px": raw,
        "transcribed_left_to_right": order,
    }


def slope(c: float, ior: float) -> float:
    return sqrt((1 - c * c) / (ior * ior - 1 + c * c))


def optical_interval(cosine: list[int], ior: list[int]) -> list[int]:
    def endpoint(c: int, n: int, upper: bool) -> int:
        numerator = (OPT_SCALE**2 - c**2) * OPT_SCALE**2
        denominator = c**2 + n**2 - OPT_SCALE**2
        squared_floor = numerator // denominator
        candidate = isqrt(squared_floor)
        return candidate + int(upper and candidate**2 * denominator < numerator)

    return [
        endpoint(cosine[1], ior[1], False),
        endpoint(cosine[0], ior[0], True),
    ]


def floor_interval(entry: list[int], depth: list[int], slopes: list[int]) -> list[int]:
    low, high = [
        x + Fraction(h * s, OPT_SCALE)
        for x, h, s in zip(entry, depth, slopes, strict=True)
    ]
    return [floor(low), ceil(high)]


def compare_options(x: Band, y: Band, openings: Record, slide: Band) -> Record:
    rows = {}
    for letter, (left, right, near, far) in sorted(openings.items()):
        left, right = left.add(slide), right.add(slide)
        scores = [
            x.low - left.high,
            right.low - x.high,
            y.low - near.high,
            far.low - y.high,
        ]
        misses = [
            left.low - x.high,
            x.low - right.high,
            near.low - y.high,
            y.low - far.high,
        ]
        admit = min(scores) > 0
        margin = min(scores) if admit else max(misses)
        rows[letter] = {"inside": admit, "margin_mm": 1000 * margin}
    return rows


def read(images: list[RGB], order: str, p: float) -> Record:
    x, y, cosine, wet = read_wet(images[0], p)
    depth, ruler = depth_read(images[1], p)
    slide, stop = rail_read(images[2], p)
    openings, park = read_hatches(images[3], order, p)
    nlo, nhi = [item / 1000 for item in INDEX_BAND]
    in_water = Band(slope(cosine.high, nhi), slope(cosine.low, nlo))
    without = Band(slope(cosine.high, 1), slope(cosine.low, 1))
    ground = x.add(depth.multiply_positive(in_water))
    straight_ground = x.add(depth.multiply_positive(without))
    choices = compare_options(ground, y, openings, slide)
    shortcut = compare_options(straight_ground, y, openings, slide)
    if any(entry["margin_mm"] <= 0 for entry in choices.values()):
        raise ValueError(f"Native refraction leaves a hatch unresolved: {choices}.")
    answer = "".join(option for option, item in choices.items() if item["inside"])
    angle = cosine.snap(OPT_SCALE)
    index = [i * 1000 for i in INDEX_BAND]
    slopes = optical_interval(angle, index)
    air_slopes = optical_interval(angle, [OPT_SCALE, OPT_SCALE])
    entry, height = x.snap(POS_SCALE), depth.snap(POS_SCALE)
    return {
        "answer": answer,
        "raw": [wet, ruler, stop, park],
        "pixel_pad": p,
        "cosine_millionths": angle,
        "index_millionths": index,
        "slope_millionths": slopes,
        "air_slope_millionths": air_slopes,
        "entry_tenth_mm": entry,
        "cross_tenth_mm": y.snap(POS_SCALE),
        "depth_tenth_mm": height,
        "slide_tenth_mm": slide.snap(POS_SCALE),
        "floor_x_tenth_mm": floor_interval(entry, height, slopes),
        "straight_floor_x_tenth_mm": floor_interval(entry, height, air_slopes),
        "apertures_tenth_mm": {
            letter: [edge.snap(POS_SCALE) for edge in bounds]
            for letter, bounds in sorted(openings.items())
        },
        "choices": choices,
        "straight_choices": shortcut,
    }


def frame_delta(a: RGB, b: RGB) -> Record:
    delta = np.max(np.abs(a.astype(np.int16) - b.astype(np.int16)), axis=2)
    yy, xx = np.where(delta > 8)
    return {
        "peak": int(delta.max()),
        "mean_max": float(delta.mean()),
        "pixels_gt8": len(xx),
        "bounds_gt8_xyxy": [int(xx.min()), int(yy.min()), int(xx.max()), int(yy.max())]
        if len(xx)
        else [],
        "rgb_exact": not bool(delta.any()),
    }


def source(root: Path, _geometry: Record, world: Record) -> Record:
    indexed = {(c["variant"], c["view"]): c for c in world["captures"]}
    official = original_images(root)
    for name, rows in official.items():
        if [row["view"] for row in rows] != list(SOURCE) or any(
            row["sha256"] != indexed[name, row["view"]]["sha256"] for row in rows
        ):
            raise ValueError(
                "Native originals were reordered or lost their render receipts."
            )
    all_packets = {"base": official["base"], "twin": official["twin"]}
    for group in range(1, 5):
        all_packets[f"omit_{group}"] = [
            indexed["base", group * 10 + role] for role in SOURCE
        ]
    frames = {
        name: [load(root, row) for row in packet]
        for name, packet in all_packets.items()
    }
    reads = {}
    sensitivity = {}
    for name, packet in frames.items():
        order = "BADC" if name == "omit_4" else "BDAC"
        native = read(packet, order, PADDING)
        extra = read(packet, order, PADDING + 1)
        expected = EXPECTED["omit_1" if name == "twin" else name]
        if native["answer"] != expected or extra["answer"] != expected:
            raise ValueError(
                f"Native source verdict differs from authored state {name}."
            )
        reads[name] = native | {
            "source_image_hashes": [row["sha256"] for row in all_packets[name]]
        }
        sensitivity[name] = extra
    if any(
        frame_delta(a, b)["peak"]
        for a, b in zip(frames["twin"], frames["omit_1"], strict=True)
    ):
        raise ValueError("Twin and corresponding withheld-image completion differ.")

    controls = {}
    for group in range(1, 5):
        rows = []
        name = f"omit_{group}"
        for role, (a, b) in enumerate(
            zip(frames["base"], frames[name], strict=True), 1
        ):
            difference = frame_delta(a, b)
            if role == group and difference["pixels_gt8"] < 400:
                raise ValueError(
                    "A withheld role does not represent a visibly changed observation."
                )
            if role != group:
                if difference["mean_max"] > 0.25 or difference["pixels_gt8"] > 150:
                    raise ValueError(
                        f"A withheld role leaks geometry across retained source capture {group}/{role}: {difference}."
                    )
                if reads["base"]["raw"][role - 1] != reads[name]["raw"][role - 1]:
                    raise ValueError(
                        f"A retained photograph changed a measured feature {group}/{role}."
                    )
            rows.append(difference)
        controls[name] = rows

    air_row = indexed["base", 51]
    air = load(root, air_row)
    air_x, _, _, air_pixels = read_wet(air, PADDING)
    native_x = reads["base"]["entry_tenth_mm"]
    if float(native_x[0] / POS_SCALE - air_x.high) <= 1.05:
        raise ValueError(
            "Removing the dielectric failed to move the apparent image by the expected optical distance."
        )
    diagnostic = reads["base"]["straight_choices"]
    if [letter for letter, row in diagnostic.items() if row["inside"]] != ["C"]:
        raise ValueError(
            "Unrefracted shortcut no longer yields a distinct native answer."
        )
    return loads(
        dumps(
            {
                "status": "conditional",
                "base": reads["base"],
                "twin": reads["twin"],
                "readings": reads,
                "sensitivity": sensitivity,
                "matched_omissions": controls,
                "removed_dielectric": {
                    "raw": air_pixels,
                    "sha256": air_row["sha256"],
                    "entry_tenth_mm": air_x.snap(POS_SCALE),
                },
            }
        )
    )
