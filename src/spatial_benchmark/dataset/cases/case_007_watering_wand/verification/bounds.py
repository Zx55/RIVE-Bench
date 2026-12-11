"""Bind independent native image metrology to bounded reflected rays."""

import itertools
import math
from dataclasses import asdict, dataclass
from pathlib import Path

import numpy as np
from PIL import Image

from spatial_benchmark.dataset.artifacts import read_json
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.cases.case_007_watering_wand.layout import RING_IDS

# Matte mark palettes measured from the final sensor output.
FOOT = (209, 129, 56)
POINT_OF_AIM = (52, 118, 191)
PLANE = (40, 160, 147)
GRID_ZERO = (166, 56, 91)
GRID_END = (208, 70, 109)
GAUGE_LOW = (47, 149, 168)
GAUGE_HIGH = (64, 196, 194)
EYES = ((155, 89, 53), (108, 101, 186), (93, 168, 72), (179, 95, 141))
TICK = (234, 221, 196)
RGB = tuple[int, int, int]
LABELS = Path(__file__).with_name("source_labels.json")
PAD = 1.5
MARK_PAD = 2.0
RETICLE_PAD = 1.0
TAG_PAD = 3.0
SOURCE_OBSERVATIONS = read_json(LABELS)


@dataclass(frozen=True)
class Band:
    lo: float
    hi: float

    @classmethod
    def around(cls: type["Band"], value: float, pad: float) -> "Band":
        return cls(value - pad, value + pad)

    @classmethod
    def fixed(cls: type["Band"], value: float) -> "Band":
        return cls(value, value)

    def __add__(self, other: "Band") -> "Band":
        return Band(self.lo + other.lo, self.hi + other.hi)

    def __sub__(self, other: "Band") -> "Band":
        return Band(self.lo - other.hi, self.hi - other.lo)

    def __mul__(self, other: "Band") -> "Band":
        vals = [a * b for a in (self.lo, self.hi) for b in (other.lo, other.hi)]
        return Band(min(vals), max(vals))

    def __truediv__(self, other: "Band") -> "Band":
        assert not other.lo <= 0 <= other.hi, other
        return self * Band(1 / other.hi, 1 / other.lo)

    def width(self) -> float:
        return self.hi - self.lo

    def square(self) -> "Band":
        lo = min(self.lo * self.lo, self.hi * self.hi)
        hi = max(self.lo * self.lo, self.hi * self.hi)
        return Band(0.0 if self.lo <= 0 <= self.hi else lo, hi)

    def sqrt(self) -> "Band":
        assert self.lo >= 0
        return Band(math.sqrt(self.lo), math.sqrt(self.hi))

    def intersection(self, other: "Band") -> "Band":
        result = Band(max(self.lo, other.lo), min(self.hi, other.hi))
        assert result.lo <= result.hi, (self, other)
        return result


@dataclass(frozen=True)
class PhotoFrame:
    pixel0: tuple[float, float]
    scale: Band
    xy0: tuple[float, float]

    def physical(self, px: float, axis: int, pad: float) -> Band:
        origin = Band.around(self.pixel0[axis], PAD)
        feature = Band.around(px, pad)
        difference = feature - origin if axis == 0 else origin - feature
        return Band.fixed(self.xy0[axis]) + difference / self.scale


def pixels(path: Path) -> np.ndarray:
    return np.asarray(Image.open(path).convert("RGB"))


def color_positions(image: np.ndarray, color: RGB) -> np.ndarray:
    ys, xs = np.where(
        np.all(np.abs(image.astype(np.int16) - np.asarray(color)) <= 2, axis=2)
    )
    assert len(xs) > 20, color
    return np.stack((xs + 0.5, ys + 0.5), axis=1)


def measure(image: np.ndarray, color: RGB) -> tuple[float, float]:
    return tuple(map(float, color_positions(image, color).mean(axis=0)))


def coordinates(image: np.ndarray, role: int) -> PhotoFrame:
    origin, end = SOURCE_OBSERVATIONS["grid_stud_pairs"][role]
    point0, point1 = measure(image, GRID_ZERO), measure(image, GRID_END)
    axis = 0 if end[0] > origin[0] else 1
    length = end[axis] - origin[axis]
    apart = abs(point1[axis] - point0[axis])
    return PhotoFrame(point0, Band.around(apart / length, 2 * PAD / length), origin)


def bead_positions(image: np.ndarray, minimum: int = 20) -> np.ndarray:
    r, g, b = image.astype(np.int16).transpose(2, 0, 1)
    mask = (b >= 125) & (b - r > 11) & (r - g > 35) & (b - g > 52)
    ys, xs = np.where(mask)
    if len(xs) < minimum:
        raise ValueError("The native violet bead is missing.")
    return np.stack((xs + 0.5, ys + 0.5), axis=1)


def image_slopes(image: np.ndarray) -> tuple[Band, Band]:
    bead_px = bead_positions(image)
    outline = (bead_px.min(axis=0) + bead_px.max(axis=0)) / 2
    reticle = color_positions(image, TICK)
    w, h = image.shape[1], image.shape[0]
    left = reticle[(reticle[:, 0] < w / 2 - 20) & (np.abs(reticle[:, 1] - h / 2) < 24)]
    right = reticle[(reticle[:, 0] > w / 2 + 20) & (np.abs(reticle[:, 1] - h / 2) < 24)]
    top = reticle[(reticle[:, 1] < h / 2 - 20) & (np.abs(reticle[:, 0] - w / 2) < 24)]
    bottom = reticle[
        (reticle[:, 1] > h / 2 + 20) & (np.abs(reticle[:, 0] - w / 2) < 24)
    ]
    if min(map(len, (left, right, top, bottom))) < 40:
        raise ValueError("A physical reticle tick was not read in the native capture.")

    lx, rx = float(left[:, 0].mean()), float(right[:, 0].mean())
    ty, by = float(top[:, 1].mean()), float(bottom[:, 1].mean())
    center = ((lx + rx) / 2, (ty + by) / 2)
    span_slope = 2 * SOURCE_OBSERVATIONS["public_premises"]["center_to_reticle_slope"]
    focal_x = Band.around((rx - lx) / span_slope, 2 * RETICLE_PAD / span_slope)
    focal_y = Band.around((by - ty) / span_slope, 2 * RETICLE_PAD / span_slope)
    focal = focal_x.intersection(focal_y)
    horizontal = Band.around(float(outline[0]) - center[0], TAG_PAD + RETICLE_PAD)
    vertical = Band.around(center[1] - float(outline[1]), TAG_PAD + RETICLE_PAD)
    return horizontal / focal, vertical / focal


@dataclass(frozen=True)
class ReturnBand:
    virtual_origin: tuple[Band, Band]
    horizontal_slope: Band
    vertical_slope: Band


def ray(photo: np.ndarray, survey: np.ndarray, role: int) -> ReturnBand:
    u, v = image_slopes(photo)
    frame = coordinates(survey, role)
    near, far = measure(survey, FOOT), measure(survey, POINT_OF_AIM)
    axis = "XY".index(SOURCE_OBSERVATIONS["face_axes"][role])
    direct_axis = frame.physical(near[axis], axis, MARK_PAD)
    virtual_axis = (
        Band.fixed(2) * frame.physical(measure(survey, PLANE)[axis], axis, MARK_PAD)
        - direct_axis
    )
    lateral_origin = frame.physical(near[role], role, MARK_PAD)
    dx = Band.around(far[0] - near[0], 2 * MARK_PAD)
    dy = Band.around(near[1] - far[1], 2 * MARK_PAD)
    rx = dx + u * dy
    ry = dy - u * dx
    horizontal_coscale = (dx.square() + dy.square()).sqrt()
    vertical = v * horizontal_coscale
    if axis == 1:
        t = dx / dy
        k = [
            (ratio + offset) / (1 - ratio * offset)
            for ratio in (t.lo, t.hi)
            for offset in (u.lo, u.hi)
        ]
        return ReturnBand(
            (lateral_origin, virtual_axis),
            Band(min(k), max(k)),
            vertical / ry,
        )

    t = dy / dx
    k = [
        (ratio - offset) / (1 + ratio * offset)
        for ratio in (t.lo, t.hi)
        for offset in (u.lo, u.hi)
    ]
    return ReturnBand(
        (virtual_axis, lateral_origin), Band(min(k), max(k)), vertical / rx
    )


def half_planes(
    first: ReturnBand, second: ReturnBand
) -> tuple[tuple[float, float, float], ...]:
    ax, ay = first.virtual_origin
    bx, by = second.virtual_origin
    a, b = first.horizontal_slope, second.horizontal_slope

    # Each of the two reflected ray intervals gives an upper and lower half-plane.
    # Forward paths to the subject have x below bx and y below ay.
    return (
        (-1.0, -a.lo, -ax.lo - a.lo * ay.lo),
        (1.0, a.hi, ax.hi + a.hi * ay.hi),
        (-b.lo, -1.0, -by.lo - b.lo * bx.lo),
        (b.hi, 1.0, by.hi + b.hi * bx.hi),
    )


def xy_envelope(bounds: tuple[tuple[float, float, float], ...]) -> tuple[Band, Band]:
    verts = []
    for (p, q, c), (r, s, d) in itertools.combinations(bounds, 2):
        det = p * s - r * q
        if abs(det) < 1e-9:
            continue
        x, y = (s * c - q * d) / det, (p * d - r * c) / det
        if all(u * x + v * y <= upper + 1e-8 for u, v, upper in bounds):
            verts.append((x, y))
    assert len(verts) >= 3, verts
    xs, ys = zip(*verts, strict=True)
    return Band(min(xs), max(xs)), Band(min(ys), max(ys))


def reading(sources: list[np.ndarray]) -> Record:
    a = ray(sources[0], sources[2], 0)
    b = ray(sources[1], sources[3], 1)
    planes = half_planes(a, b)
    x, y = xy_envelope(planes)
    lens_height = Band.fixed(
        SOURCE_OBSERVATIONS["public_premises"]["level_hood_lens_height_m"]
    )
    za = lens_height + a.vertical_slope * (a.virtual_origin[1] - y)
    zb = lens_height + b.vertical_slope * (b.virtual_origin[0] - x)
    z = za.intersection(zb)
    extent = coordinates(sources[4], 2)
    lower = measure(sources[4], GAUGE_LOW)
    upper = measure(sources[4], GAUGE_HIGH)
    tether = Band.around(lower[1] - upper[1], 2 * MARK_PAD) / extent.scale

    choices = {}
    eyes = {}
    for name, marker in zip(RING_IDS, EYES, strict=True):
        row = SOURCE_OBSERVATIONS["eye_row_plaques"][name]
        u, v = measure(sources[4], marker)
        ex = extent.physical(u, 0, MARK_PAD)
        ez = extent.physical(v, 1, MARK_PAD)
        eyes[name] = [asdict(ex), asdict(Band.fixed(row)), asdict(ez)]
        distance = (
            (ex - x).square() + (Band.fixed(row) - y).square() + (ez - z).square()
        ).sqrt()
        signed = tether - distance
        choices[name] = {
            "distance_m": asdict(distance),
            "signed_m": asdict(signed),
            "outcome": "yes"
            if signed.lo > 0
            else "no"
            if signed.hi < 0
            else "unresolved",
        }

    return {
        "ray_x_per_y": asdict(a.horizontal_slope),
        "return_bands": [asdict(a), asdict(b)],
        "eye_bands": eyes,
        "plan_half_planes": planes,
        "ray_y_per_x": asdict(b.horizontal_slope),
        "marker_xyz_m": [asdict(coordinate) for coordinate in (x, y, z)],
        "vertical_independent": [asdict(za), asdict(zb)],
        "tether_band_m": asdict(tether),
        "choices": choices,
    }
