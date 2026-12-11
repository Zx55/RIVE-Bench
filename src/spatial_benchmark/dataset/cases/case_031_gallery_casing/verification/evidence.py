"""Ground a shared tile chart and conservative source distances in the native RGBs."""

from math import ceil, floor
from pathlib import Path

import numpy as np
from PIL import Image

from spatial_benchmark.dataset.artifacts import read_json, sha
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.cases.case_031_gallery_casing.layout import (
    FILMS,
    SOURCE,
)
from spatial_benchmark.dataset.packets.originals import VARIANTS, original_images
from spatial_benchmark.verification.evidence.floor_bounds import FloorBounds, subtract

GRID_RADIUS = 2.0
FEATURE_RADIUS = 3.0
BAND = tuple[int, int]
MARKS = Path(__file__).with_name("rgb-marks.json")


def native_rgb(root: Path, row: Record, role: int) -> np.ndarray:
    path = root / row["path"]
    if sha(path.read_bytes()) != row["sha256"]:
        raise ValueError(f"The native source or control changed at {path}.")
    with Image.open(path) as image:
        if image.size != FILMS[role].pixels:
            raise ValueError(f"Unexpected resolution for {path}.")
        return np.array(image.convert("RGB"), dtype=np.uint8)


def pixels_around(image: np.ndarray, point: list[float], radius: int) -> np.ndarray:
    x, y = (round(n - 0.5) for n in point[:2])
    patch = image[y - radius : y + radius + 1, x - radius : x + radius + 1]
    if patch.shape != (2 * radius + 1, 2 * radius + 1, 3):
        raise ValueError(f"Clipped sample near the declared mark {point}.")
    return patch.astype(np.int16)


def check_grid(image: np.ndarray, anchors: list[list[float]]) -> None:
    for point in anchors:
        patch = pixels_around(image, point, 5).mean(axis=-1)
        corner = patch[0:11:10, 0:11:10].mean()
        ledge = min(patch[4:7, 5].min(), patch[5, 4:7].min())
        if corner - ledge < 9:
            raise ValueError(f"Grout contrast is too weak near {point}.")


def check_feature(image: np.ndarray, name: str, center: list[float]) -> None:
    patch = pixels_around(image, center, 3)
    r, g, b = np.moveaxis(patch, -1, 0)
    match name:
        case "green":
            supported = (g - r > 22) & (g - b > 9)
        case "blue":
            supported = (b - r > 35) & (b - g > 14)
        case "brass":
            supported = (r - b > 37) & (g - b > 12)
        case "masonry":
            supported = patch.max(axis=-1) < 32
        case _:
            supported = patch.max(axis=-1) < 57
    if np.count_nonzero(supported) < 3:
        raise ValueError(f"The native source lacks the {name} witness at {center}.")


def measure_view(
    image: np.ndarray, annotation: Record
) -> tuple[dict[str, tuple[tuple[float, float], tuple[float, float]]], float]:
    grid = annotation["grid"]
    check_grid(image, grid)
    chart = FloorBounds.fit(grid, [GRID_RADIUS] * len(grid))
    if chart.calibration_residual > 0.025:
        raise ValueError("Counted grout seam grid does not match one affine floor.")
    values = {}
    for name, px in annotation["features"].items():
        check_feature(image, name, px)
        x, y = chart.ground_band(px, FEATURE_RADIUS)
        u, v = chart.tile_origin
        values[name] = ((x[0] + u, x[1] + u), (y[0] + v, y[1] + v))
    return values, chart.calibration_residual


def milli(bounds: tuple[float, float]) -> BAND:
    return floor(bounds[0] * 1000), ceil(bounds[1] * 1000)


def plus(a: BAND, b: BAND) -> BAND:
    return a[0] + b[0], a[1] + b[1]


def minus(a: BAND, b: BAND) -> BAND:
    return a[0] - b[1], a[1] - b[0]


def twice(a: BAND) -> BAND:
    return 2 * a[0], 2 * a[1]


def square(a: BAND) -> BAND:
    p, q = (x * x for x in a)
    return (0 if a[0] <= 0 <= a[1] else min(p, q)), max(p, q)


def fit_reading(
    images: list[np.ndarray],
    marks: dict[str, Record],
    originals: list[Record],
) -> Record:
    results = [
        measure_view(image, marks[str(role)])
        for role, image in zip(SOURCE, images, strict=True)
    ]
    facing, p, q, aisle = [points for points, _ in results]
    total = milli(subtract(facing["blue"][0], facing["green"][0]))
    green = milli(subtract(p["masonry"][0], p["green"][0]))
    blue = milli(subtract(q["masonry"][0], q["blue"][0]))
    centerline = milli(aisle["brass"][1])
    sites = {
        name: [
            milli(subtract(aisle[name][0], aisle["green"][0])),
            milli(aisle[name][1]),
        ]
        for name in "ABCD"
    }
    center2 = plus(green, minus(total, blue))
    if minus(minus(total, blue), green)[0] <= 0:
        raise ValueError("The source chart cannot separate the two recesses.")
    bounds = {
        name: plus(
            square(minus(twice(x), center2)),
            square(twice(minus(y, centerline))),
        )
        for name, (x, y) in sites.items()
    }
    selected = min(bounds, key=lambda name: bounds[name][1])
    margin = (
        min(bound[0] for name, bound in bounds.items() if name != selected)
        - bounds[selected][1]
    )
    if margin <= 0:
        raise ValueError(f"Source distance intervals overlap at {bounds}.")

    return {
        "source_sha256": [row["sha256"] for row in originals],
        "grid_and_feature_pixels": marks,
        "grid_radius_px": GRID_RADIUS,
        "feature_radius_px": FEATURE_RADIUS,
        "max_grid_fit_residual_tiles": round(max(error for _, error in results), 6),
        "total": list(total),
        "green": list(green),
        "blue": list(blue),
        "center2": list(center2),
        "centerline": list(centerline),
        "sockets": {name: [list(x), list(y)] for name, (x, y) in sites.items()},
        "four_times_squared_millitiles": {
            name: list(span) for name, span in bounds.items()
        },
        "min_margin_squared_tiles": margin / 4_000_000,
        "answer": selected,
    }


def compare(first: np.ndarray, second: np.ndarray, critical: bool) -> Record:
    delta = np.abs(first.astype(np.int16) - second).max(axis=-1)
    peak = int(delta.max())
    mean = round(float(delta.mean()), 8)
    changed = int(np.count_nonzero(delta > 8))
    if critical and changed < 680:
        raise ValueError(
            f"The supposedly changed source shows only {changed} changed pixels."
        )
    if not critical and (peak > 8 or mean > 0.22):
        raise ValueError(
            f"The held-out control leaks to a retained view: {peak}, {mean}."
        )
    return {
        "pixel_identical": peak == 0,
        "max_channel_delta": peak,
        "mean_max_delta": mean,
        "pixels_over_eight": changed,
    }


def source(root: Path, _geometry: Record, world: Record) -> Record:
    indexed = {(row["variant"], row["view"]): row for row in world["captures"]}
    candidate = original_images(root)
    annotations = read_json(MARKS)
    readings = {}
    images = {}
    for variant in VARIANTS:
        data = candidate[variant]
        if tuple(p["view"] for p in data) != SOURCE:
            raise ValueError("The question addresses the four original role numbers.")
        for row, role in zip(data, SOURCE, strict=True):
            capture = indexed[variant, role]
            if (row["path"], row["sha256"]) != (capture["path"], capture["sha256"]):
                raise ValueError("The source was not the inspected gallery RGB.")
        native = [
            native_rgb(root, node, role)
            for node, role in zip(data, SOURCE, strict=True)
        ]
        images[variant] = native
        readings[variant] = fit_reading(native, annotations[variant], data)

    controls = {}
    for omit in SOURCE:
        name = f"omit_{omit}"
        data = [indexed["base", 5 + (omit - 1) * 4 + role - 1] for role in SOURCE]
        rows = [
            native_rgb(root, row, role) for row, role in zip(data, SOURCE, strict=True)
        ]
        marks = annotations["base"] | annotations[name]
        readings[name] = fit_reading(rows, marks, data)
        controls[name] = {
            str(role): compare(original, alternate, role == omit)
            for role, original, alternate in zip(
                SOURCE, images["base"], rows, strict=True
            )
        }

    return {
        "assumptions": [
            "The core is a rectangular continuous fill between the two service recesses.",
            "The same square tile chart relates the facing and local endpoint spans.",
            "The brass inlay lies on the lengthwise midpoint of the core width.",
            "Measure horizontal Euclidean distance to the center of a socket.",
        ],
        "readings": readings,
        "controls": controls,
        "native_mark_file_sha256": sha(MARKS.read_bytes()),
    }
