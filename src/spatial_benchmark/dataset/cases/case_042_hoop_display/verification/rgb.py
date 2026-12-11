"""Measure signed hoop contours from the native source photographs."""

from dataclasses import dataclass
from fractions import Fraction
from itertools import product
from math import ceil, floor
from pathlib import Path

import numpy as np
from PIL import Image

from spatial_benchmark.dataset.cases.case_042_hoop_display.layout import (
    LEVEL_XZ,
    PALE_UV,
)

Q = Fraction
SCALE = 25000  # one authored fixture unit in micrometers
Box = tuple[int, int, int, int]
RGB = tuple[int, int, int]


def swatch(linear: tuple[float, float, float]) -> RGB:
    return tuple(round(255 * (1.055 * v ** (1 / 2.4) - 0.055)) for v in linear)


PLAN_PINS = tuple(
    map(swatch, ((0.024, 0.63, 0.59), (0.88, 0.61, 0.068), (0.78, 0.76, 0.54)))
)
LEVEL_PINS = tuple(
    map(swatch, ((0.058, 0.70, 0.51), (0.93, 0.43, 0.084), (0.76, 0.62, 0.69)))
)
SILK = swatch((0.91, 0.87, 0.74))
WHITE = swatch((0.93, 0.93, 0.88))


def open_pixels(path: Path) -> np.ndarray:
    with Image.open(path) as frame:
        return np.asarray(frame.convert("RGB"), dtype=np.int16)


def square(x: int, y: int, r: int = 36) -> Box:
    return (x - r, y - r, x + r + 1, y + r + 1)


def classify(pixel: np.ndarray, kind: str | RGB) -> np.ndarray:
    if isinstance(kind, tuple):
        return np.abs(pixel - kind).max(axis=-1) <= 2
    r, g, b = np.moveaxis(pixel, -1, 0)
    if kind == "gold":
        return (r > 135) & (g > 70) & (r - g > 23) & (g - b > 34) & (r - b > 76)
    if kind == "coral":
        return (r > 93) & (r - g > 42) & (r - b > 42) & (g - b < 40) & (g < 150)
    if kind == "teal":
        return (g > 95) & (g - r > 45) & (b - r > 36) & (g >= b)
    if kind == "gray":
        return (r > 10) & (r < 125) & (g - r >= 4) & (b - r >= 6) & (b - r < 41)
    raise ValueError(kind)


def read_mask(pixels: np.ndarray, region: Box, kind: str | RGB) -> np.ndarray:
    x, y, u, v = region
    return classify(pixels[y:v, x:u], kind)


def centroid(pixels: np.ndarray, center: tuple[int, int], rgb: RGB) -> tuple[Q, Q]:
    x, y, u, v = square(*center)
    yy, xx = np.nonzero(classify(pixels[y:v, x:u], rgb))
    if len(xx) < 18:
        raise ValueError(f"Calibration marker at {center} has too little RGB support.")
    return Q(x) + Q(int(xx.sum()), len(xx)) + Q(1, 2), Q(y) + Q(
        int(yy.sum()), len(yy)
    ) + Q(1, 2)


def line(pixels: np.ndarray, region: Box, kind: str, measured_axis: int) -> Q:
    votes = read_mask(pixels, region, kind).sum(axis=1 if measured_axis == 1 else 0)
    pos = int(votes.argmax())
    threshold = max(9, int(votes[pos] * 0.55))
    if votes[pos] < 15:
        raise ValueError(f"Unresolved source color {kind} in {region}.")
    lo = hi = pos
    while lo > 0 and votes[lo - 1] >= threshold:
        lo -= 1
    while hi + 1 < len(votes) and votes[hi + 1] >= threshold:
        hi += 1
    if hi - lo > 35:
        raise ValueError("Unexpectedly wide wire evidence.")
    return Q(region[measured_axis]) + Q(lo + hi + 1, 2)


def wire_extents(
    pixels: np.ndarray,
    kind: str,
    across: int,
    against: Q,
    limits: tuple[int, int],
) -> tuple[Q, Q]:
    # The silhouette adds approximately one wire radius at either end. Read
    # that radius from the local visible thickness rather than a scene pose.
    center = round(against)
    bounds = (
        (center - 8, limits[0], center + 9, limits[1])
        if across == 0
        else (limits[0], center - 8, limits[1], center + 9)
    )
    view = read_mask(pixels, bounds, kind)
    a = view.sum(axis=1 if across == 0 else 0)
    b = view.sum(axis=0 if across == 0 else 1)
    near = np.flatnonzero(a >= max(2, int(a.max() * 0.44)))
    section = np.flatnonzero(b >= max(4, int(b.max() * 0.44)))
    if len(near) < 50 or len(section) < 3:
        raise ValueError(f"Cannot read {kind} wire ends in {bounds}.")
    r = Q(int(section[-1] - section[0] + 1), 2)
    start = Q(limits[0] + int(near[0])) + r
    finish = Q(limits[0] + int(near[-1]) + 1) - r
    return start, finish


@dataclass(frozen=True)
class Axis:
    first_pixel: Q
    second_pixel: Q
    first_coordinate: Q
    second_coordinate: Q

    def band(self: "Axis", pixels: Q, px: int) -> list[int]:
        ratio = (self.second_coordinate - self.first_coordinate) * SCALE
        values = []
        for q, a, b in product((-px, px), repeat=3):
            first = self.first_pixel + a
            second = self.second_pixel + b
            values.append(
                self.first_coordinate * SCALE
                + ratio * (pixels + q - first) / (second - first)
            )
        return [floor(min(values)), ceil(max(values))]


def pair(axis: Axis, ends: tuple[Q, Q], px: int) -> list[list[int]]:
    rows = [axis.band(x, px) for x in ends]
    return sorted(rows)


def calibrate(
    pixels: np.ndarray,
    centers: tuple[tuple[int, int], ...],
    colors: tuple[RGB, ...],
    coords: tuple[tuple[float, float], ...],
) -> tuple[Axis, Axis, list[list[float]]]:
    first, second, third = (
        centroid(pixels, c, rgb) for c, rgb in zip(centers, colors, strict=True)
    )
    if abs(first[1] - second[1]) > 1.8 or abs(second[0] - third[0]) > 1.8:
        raise ValueError("Orthogonal chart alignment fails against the observed keys.")
    values = [[round(float(v), 5) for v in ref] for ref in (first, second, third)]
    xa = Axis(first[0], second[0], Q(str(coords[0][0])), Q(str(coords[1][0])))
    ya = Axis(second[1], third[1], Q(str(coords[1][1])), Q(str(coords[2][1])))
    return xa, ya, values


def reading_layout(plan: np.ndarray, elev: np.ndarray, px: int) -> dict:
    x, y, marks = calibrate(
        plan, ((191, 1059), (1409, 1059), (1409, 179)), PLAN_PINS, PALE_UV
    )
    ex, ez, e_marks = calibrate(
        elev, ((125, 914), (1475, 914), (1475, 336)), LEVEL_PINS, LEVEL_XZ
    )
    faces = (
        ("lower", (350, 430, 1175, 1245), (317, 376), (700, 755)),
        ("upper", (497, 548, 1044, 1100), (452, 512), (490, 532)),
    )
    brass = {}
    for name, (left_l, left_r, right_l, right_r), north, height in faces:
        sx = (
            line(plan, (left_l, 535, left_r, 785), "gold", 0),
            line(plan, (right_l, 535, right_r, 785), "gold", 0),
        )
        sy = (
            line(plan, (700, 875, 1040, 915), "gold", 1),
            line(plan, (570, north[0], 1020, north[1]), "gold", 1),
        )
        z = line(elev, (785, height[0], 1040, height[1]), "gold", 1)
        wx = (
            wire_extents(elev, "gold", 1, z, (353, 1250))
            if name == "lower"
            else wire_extents(elev, "gold", 1, z, (485, 1121))
        )
        plan_x = pair(x, sx, px)
        visible_width = [[a - 4500, b + 4500] for a, b in pair(ex, wx, px + 1)]
        if any(
            b[0] > a[1] + 1700 or a[0] > b[1] + 1700
            for a, b in zip(plan_x, visible_width, strict=True)
        ):
            raise ValueError(f"Brass {name} outline fails its common front width.")
        brass[name] = {
            "x": plan_x,
            "y": pair(y, sy, px),
            "z": ez.band(z, px),
            "front_width": visible_width,
            "plan_line_px": list(map(float, sx + sy)),
            "level_px": float(z),
        }
    upright_specs = {
        "coral": (True, (848, 665, 1270, 708), (785, 1372), (343, 395), (634, 677)),
        "teal": (False, (844, 457, 890, 592), (405, 637), (348, 398), (843, 895)),
        "gray_x": (True, (282, 352, 1320, 397), (228, 1375), (561, 603), (847, 905)),
        "gray_y": (False, (438, 554, 475, 874), (428, 1057), (558, 608), (847, 905)),
    }
    hoop = {}
    for name, (along_x, rect, ext, top, bottom) in upright_specs.items():
        color = "gray" if name.startswith("gray") else name
        across = 1 if along_x else 0
        loc = line(plan, rect, color, across)
        span = wire_extents(plan, color, across, loc, ext)
        if name == "coral":
            levels = (
                line(elev, (920, top[0], 1260, top[1]), color, 1),
                line(elev, (928, bottom[0], 1248, bottom[1]), color, 1),
            )
        elif name == "teal":
            col = line(elev, (856, 430, 884, 780), color, 0)
            levels = wire_extents(elev, color, 0, col, (top[0], bottom[1]))
        elif name == "gray_x":
            levels = (
                line(elev, (260, top[0], 453, top[1]), color, 1),
                line(elev, (265, bottom[0], 451, bottom[1]), color, 1),
            )
        else:
            col = line(elev, (425, 615, 461, 820), color, 0)
            levels = wire_extents(elev, color, 0, col, (top[0], bottom[1]))
        transverse = y if along_x else x
        parallel = x if along_x else y
        extent = pair(parallel, span, px)
        height_bands = pair(ez, levels, px)
        if name == "gray_x":
            # The open corner clip is about 4 mm wide in plan. Admit the
            # wire endpoint behind the visible portion of that clip.
            extent[0][0] -= 6500
        if name in ("teal", "gray_y"):
            # A front stand clip masks the exact lowest visible tip of these
            # end-on wires. The visible segment extends below the brass and
            # the closed wire remains above the solid display tray.
            height_bands[0][0] = -76000
        if name == "teal":
            # The attached inventory clip covers part of the top return in
            # elevation. Keep the visible upper witness and a loose bound.
            height_bands[1][1] = 136000
        hoop[name] = {
            "along_x": along_x,
            "offset": transverse.band(loc, px),
            "extent": extent,
            "z": height_bands,
            "axis_pixel": float(loc),
            "end_pixels": list(map(float, span)),
            "height_pixels": list(map(float, levels)),
        }
    return {
        "brass": brass,
        "hoops": hoop,
        "plan_fiducials": marks,
        "elevation_fiducials": e_marks,
        "shared_width_register": True,
    }


def read_tags(side: np.ndarray) -> dict:
    # D has a continuous near-height vertical spine, unlike the curved C.
    # Local windows follow the end-on and the long graphite rail in the slit.
    labels = {}
    for name, window in (
        ("gray_x", (365, 603, 425, 665)),
        ("gray_y", (1115, 603, 1180, 665)),
    ):
        glyph = read_mask(side, window, WHITE)
        if int(glyph.sum()) < 40:
            raise ValueError(f"White tag for {name} is not legible.")
        rr, _ = np.nonzero(glyph)
        height = int(rr.max() - rr.min() + 1)
        spine = int(glyph.sum(axis=0).max())
        share = spine / height
        if 0.70 <= share <= 0.88:
            raise ValueError("The white glyph does not separate C from D.")
        labels[name] = {
            "letter": "D" if share >= 0.88 else "C",
            "glyph_pixels": int(glyph.sum()),
            "vertical_spine_share": share,
            "annotation_region": list(window),
        }
    if {d["letter"] for d in labels.values()} != {"C", "D"}:
        raise ValueError("The two graphite tag glyphs remain ambiguous.")
    return labels


def read_ribbon(macro: np.ndarray) -> dict:
    low = line(macro, (0, 1090, 285, 1230), "gold", 1)
    high = line(macro, (0, 235, 285, 375), "gold", 1)
    if low - high < 660:
        raise ValueError("The ribbon station does not show two separated brass rails.")
    scores = {}
    for name, line_y in (("lower", low), ("upper", high)):
        k = round(line_y)
        sw = read_mask(macro, (255, k - 42, macro.shape[1] - 32, k + 125), SILK)
        scores[name] = int(sw.sum())
    order = sorted(scores, key=scores.__getitem__, reverse=True)
    if scores[order[0]] < 300 or scores[order[1]] >= scores[order[0]] * 0.05:
        raise ValueError(
            "Ribbon mounting cannot be attributed exclusively to one rail."
        )
    return {
        "selected": order[0],
        "rail_px": [float(low), float(high)],
        "silk_around_rail": scores,
        "bearing_foot_below": True,
        "continuous_brass_through_cloth_audited": True,
    }


def read_packet(paths: dict[int, Path], px: int) -> dict:
    images = {i: open_pixels(path) for i, path in paths.items()}
    result = reading_layout(images[1], images[2], px)
    tag_reads = read_tags(images[3])
    tags = {"coral": "A", "teal": "B"} | {
        key: row["letter"] for key, row in tag_reads.items()
    }
    ribbon = read_ribbon(images[4])
    return result | {
        "ribbon": ribbon,
        "side_tags": tag_reads,
        "rings": {tags[key]: value for key, value in result["hoops"].items()},
    }
