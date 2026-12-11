"""Bind native RGB annotations to conservative optical and floor-chart bands."""

from fractions import Fraction as F
from itertools import product
from json import dumps, loads
from math import ceil, floor
from pathlib import Path

import numpy as np
from PIL import Image

from spatial_benchmark.dataset.artifacts import sha
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.cases.case_003_two_mirror_inspection.layout import (
    ORIGINALS,
    interval_crossings,
)
from spatial_benchmark.dataset.packets.originals import (
    VARIANTS,
    image_path,
    original_images,
)

Point = tuple[int, int]
Band = tuple[F, F]
# Manually checked proposed mark centers against the native raster. Grid pairs
# are the visible square paving joints next to the permanent survey tabs.
ANCHORS = {
    2: (((0, 0), (75, 406)), ((7000, 0), (1436, 310)), ((0, 1000), (61, 211))),
    3: (
        ((-2500, 2000), (246, 327)),
        ((0, 2000), (1000, 366)),
        ((-2500, 3000), (262, 25)),
    ),
    4: (
        ((2000, 3500), (120, 307)),
        ((5000, 3500), (1139, 361)),
        ((2000, 3000), (111, 477)),
    ),
    5: (
        ((1500, 1500), (160, 496)),
        ((5000, 1500), (1160, 461)),
        ((1500, 2500), (150, 210)),
    ),
    6: (
        ((2000, 5000), (302, 378)),
        ((5000, 5000), (1136, 408)),
        ((2000, 6000), (312, 101)),
    ),
}
MARKS = {
    2: {"lens": (269, 392), "aim": (939, 181), "brass": (1037, 191)},
    3: {"blue": (707, 191)},
    4: {"track": (463, 257)},
    5: {
        "A": (244, 464),
        "B": (1002, 438),
        "front": (270, 130),
        "back": (269, 110),
        "00": (415, 115),
        "01": (524, 111),
        "10": (761, 103),
        "11": (836, 100),
    },
    6: {
        "C": (283, 127),
        "D": (1089, 156),
        "front": (279, 485),
        "back": (280, 465),
        "00": (379, 478),
        "01": (460, 481),
        "10": (678, 489),
        "11": (754, 492),
    },
}
# Same marks on the twin except the relocated screen lips in Image 5.
TWIN_SOUTH_LIPS = {
    "00": (315, 118),
    "01": (398, 116),
    "10": (641, 107),
    "11": (759, 103),
}


def delta(a: Point, b: Point) -> Point:
    return a[0] - b[0], a[1] - b[1]


def cross(a: Point, b: Point) -> int:
    return a[0] * b[1] - a[1] * b[0]


def corners(p: Point, radius: int) -> tuple[Point, ...]:
    return tuple(
        product((p[0] - radius, p[0] + radius), (p[1] - radius, p[1] + radius))
    )


def inverse(view: int, mark: Point) -> tuple[Band, Band]:
    """Bound an affine registration with one pixel on anchors and two on marks."""
    (o, po), (xr, px), (yr, py) = ANCHORS[view]
    xs, ys = [], []
    for i, j, k, a in product(
        corners(po, 1), corners(px, 1), corners(py, 1), corners(mark, 2)
    ):
        b1, b2, d = delta(j, i), delta(k, i), delta(a, i)
        den = cross(b1, b2)
        if den * ((xr[0] - o[0]) * (yr[1] - o[1])) >= 0:
            raise ValueError("The registered paving axes must keep image handedness.")
        xs.append(o[0] + (xr[0] - o[0]) * F(cross(d, b2), den))
        ys.append(o[1] + (yr[1] - o[1]) * F(cross(b1, d), den))
    return (min(xs), max(xs)), (min(ys), max(ys))


def slope() -> Band:
    (_, po), (_, px), _ = ANCHORS[2]
    samples = []
    for i, j, a, b in product(
        corners(po, 1),
        corners(px, 1),
        corners(MARKS[2]["lens"], 2),
        corners(MARKS[2]["aim"], 2),
    ):
        axis, guide = delta(j, i), delta(b, a)
        # Square paving cancels the common scale in the angular calculation.
        along_axis = axis[0] * guide[0] + axis[1] * guide[1]
        if along_axis <= 0:
            raise ValueError("The forward guide no longer follows the opening.")
        samples.append(F(-cross(axis, guide), along_axis))
    # Further slope error reserved for the native optical disk vs. hood axis.
    return min(samples) - F(1, 1000), max(samples) + F(1, 1000)


def expanded(band: Band) -> tuple[int, int]:
    return floor(band[0]), ceil(band[1])


def rounded(values: tuple[Band, Band]) -> list[tuple[int, int]]:
    return [expanded(x) for x in values]


def red_region(image: np.ndarray) -> np.ndarray:
    r, g, b = image.astype(np.int16).transpose(2, 0, 1)
    return (r > 135) & (r > 1.8 * g) & (r > 2.0 * b)


def optical_marks(image: np.ndarray) -> Record:
    y, x = np.where(red_region(image))
    if len(x) < 9500:
        raise ValueError(
            "The red disk has lost coherent support inside the nested frame."
        )
    height, width = image.shape[:2]
    columns = []
    for rows in (slice(0, 14), slice(-14, None)):
        start = width // 2 - 16
        patch = image[rows, start : start + 32].astype(np.int16)
        r, g, b = patch.transpose(2, 0, 1)
        _, cx = np.where((g > 150) & (r >= g) & (b > 127))
        if len(cx) < 36:
            raise ValueError("A physical hood-axis notch is no longer legible.")
        columns.append(float(cx.mean() + start))
    center = float(x.mean()), float(y.mean())
    axis = float(sum(columns) / len(columns)), (height - 1) / 2
    if any(abs(a - b) > 2 for a, b in zip(center, axis, strict=True)):
        raise ValueError("The disk center leaves the near-axis angular band.")
    # The center-row witnesses show a nested blue surround separated from amber by black.
    amber = image[height // 2, 60].astype(int)
    blue = image[height // 2, 120].astype(int)
    if not (amber[0] > amber[1] > amber[2] and blue[2] > blue[1] > blue[0]):
        raise ValueError(
            "The Brass and Blue surrounds are no longer independently visible."
        )
    return {
        "red_disk_center_px": center,
        "red_pixels": len(x),
        "axis_px": axis,
        "axis_notch_columns": columns,
        "maximum_direction_slope_delta": 0.001,
    }


def patch(image: np.ndarray, mark: Point, radius: int) -> np.ndarray:
    x, y = mark
    result = image[y - radius : y + radius + 1, x - radius : x + radius + 1]
    if result.shape != (2 * radius + 1, 2 * radius + 1, 3):
        raise ValueError(f"Missing visible mark patch {mark}.")
    return result


def line_contrast(pixels: np.ndarray) -> float:
    channels = pixels.astype(float).reshape(-1, 3)
    return float(
        (
            np.quantile(channels, 0.85, axis=0) - np.quantile(channels, 0.15, axis=0)
        ).max()
    )


def chart_marks(view: int, marks: dict[str, Point], image: np.ndarray) -> Record:
    seams = [line_contrast(patch(image, p, 5)) for _, p in ANCHORS[view]]
    cues = {name: line_contrast(patch(image, p, 5)) for name, p in marks.items()}
    if min(seams) < 7 or min(cues.values()) < 8:
        raise ValueError(
            f"View {view} lost a visible line or named mark: {seams}, {cues}."
        )
    return {
        "anchor_world_mm_px": ANCHORS[view],
        "anchor_seam_contrast": seams,
        "marks_px": marks,
        "cue_contrast": cues,
        "coordinate_bands_mm": {
            key: rounded(inverse(view, p)) for key, p in marks.items()
        },
    }


def read_originals(root: Path, manifest: list[Record], variant: str) -> Record:
    frames = []
    annotations = {
        **MARKS,
        5: {**MARKS[5], **TWIN_SOUTH_LIPS} if variant == "twin" else MARKS[5],
    }
    if [row["view"] for row in manifest] != list(ORIGINALS):
        raise ValueError("The six original photos must preserve the registered order.")
    for entry in manifest:
        view = entry["view"]
        path = image_path(root, entry["path"])
        digest = sha(path.read_bytes())
        if digest != entry["sha256"]:
            raise ValueError("An inspected original changed after review.")
        with Image.open(path) as pixels:
            image = np.asarray(pixels.convert("RGB"))
        observed = (
            optical_marks(image)
            if view == 1
            else chart_marks(view, annotations[view], image)
        )
        frames.append({"view": view, "sha256": digest, **observed})

    m1 = expanded(inverse(2, annotations[2]["brass"])[0])
    m2 = expanded(inverse(3, annotations[3]["blue"])[0])
    cx, cy = rounded(inverse(2, annotations[2]["lens"]))
    tx = expanded(inverse(4, annotations[4]["track"])[0])
    s = expanded(tuple(bound * 10000 for bound in slope()))
    unroll = 2 * (m1[0] - m2[1]) + tx[0] - cx[1], 2 * (m1[1] - m2[0]) + tx[1] - cx[0]
    ty = expanded(
        (cy[0] + F(s[0] * unroll[0], 10000), cy[1] + F(s[1] * unroll[1], 10000))
    )
    results = {}
    for view, stations in ((5, "AB"), (6, "CD")):
        marks = annotations[view]
        ys = [inverse(view, marks[key])[1] for key in ("front", "back")]
        ys_band = floor(ys[0][0]), ceil(ys[1][1])
        gaps = [
            [expanded(inverse(view, marks[f"{gap}{edge}"])[0]) for edge in range(2)]
            for gap in range(2)
        ]
        for key in stations:
            x_eye, y_eye = rounded(inverse(view, marks[key]))
            between = (
                y_eye[1] < ys_band[0] < ys_band[1] < ty[0]
                or ty[1] < ys_band[0] < ys_band[1] < y_eye[0]
            )
            if not between:
                raise ValueError(
                    f"{variant}/{key}: the ray interval no longer crosses both faces."
                )
            ray = expanded(interval_crossings(x_eye, y_eye, tx, ty, ys_band))
            passes = [min(ray[0] - a[1], b[0] - ray[1]) for a, b in gaps]
            misses = [max(a[0] - ray[1], ray[0] - b[1]) for a, b in gaps]
            hit, miss = max(passes), min(misses)
            if max(hit, miss) <= 0:
                raise ValueError(
                    f"{variant}/{key}: original readings leave both outcomes open."
                )
            results[key] = {
                "crossing_mm": ray,
                "gaps_mm": gaps,
                "clearance_lower_mm": hit if hit > 0 else -miss,
                "admitting_gap": passes.index(hit) if hit > 0 else None,
                "screen_y_mm": ys_band,
                "answer": hit > 0,
            }
    return {
        "slope_per_10000": s,
        "camera_x_mm": cx,
        "camera_y_mm": cy,
        "brass_plane_x_mm": m1,
        "blue_plane_x_mm": m2,
        "track_x_mm": tx,
        "unfolded_run_mm": unroll,
        "target_y_mm": ty,
        "verdicts": results,
        "answer": "".join(k for k, v in results.items() if v["answer"]),
        "frames": frames,
    }


def source(root: Path, geometry: Record, world: Record) -> Record:
    manifests = original_images(root)
    captures = {(row["variant"], row["view"]): row for row in world["captures"]}
    for variant, manifest in manifests.items():
        for original in manifest:
            captured = captures[variant, original["view"]]
            if any(original[key] != captured[key] for key in ("path", "sha256")):
                raise ValueError(
                    "An original does not match the physical capture receipt."
                )
    result = {
        "source_kind": "native RGB survey mark intervals",
        "world_role": "ordered first-surface path followed by two low-screen charts",
        "anchor_radius_px": 1,
        "feature_radius_px": 2,
        "readings": {
            variant: read_originals(root, manifests[variant], variant)
            for variant in VARIANTS
        },
    }
    return loads(dumps(result))
