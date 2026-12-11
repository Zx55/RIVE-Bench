"""Check ground rectangles against hash-bound, visually reviewed photo polygons."""

from itertools import product
from pathlib import Path

import numpy as np
from PIL import Image

from spatial_benchmark.dataset.artifacts import read_json, sha
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.verification.evidence.floor_bounds import (
    PIXEL_SCALE,
    FloorBounds,
)

Rect = tuple[int, int, int, int]


def checked_polygon(points: list[list[float]], size: tuple[int, int]) -> np.ndarray:
    polygon = np.array(points, dtype=float)
    width, height = size
    if (
        polygon.ndim != 2
        or polygon.shape[1] != 2
        or len(polygon) < 3
        or not np.isfinite(polygon).all()
        or (polygon < 0).any()
        or (polygon >= (width, height)).any()
    ):
        raise ValueError("A clear-region annotation must lie in its original image.")

    edges = np.roll(polygon, -1, axis=0) - polygon
    turns = edges[:, 0] * np.roll(edges[:, 1], -1) - edges[:, 1] * np.roll(
        edges[:, 0], -1
    )
    if (turns < 0).all():
        polygon = polygon[::-1]
    elif not (turns > 0).all():
        raise ValueError("A clear-region annotation needs a strictly convex boundary.")
    return polygon


def within(
    bounds: FloorBounds, rectangle: Rect, polygon: np.ndarray, tile_mm: int
) -> bool:
    left, bottom, right, top = rectangle
    if left >= right or bottom >= top:
        raise ValueError("A ground rectangle must have positive area.")

    image = (polygon - bounds.pixel_origin) / PIXEL_SCALE
    edges = np.roll(image, -1, axis=0) - image
    for xx, yy in product((left, right), (bottom, top)):
        x, y = np.array((xx, yy)) / tile_mm - bounds.tile_origin
        # Positive denominator plus affine homogeneous half-spaces certify
        # the entire closed rectangle from its four corners, under every fit.
        if bounds.range_of([0, 0, 0, 0, 0, 0, x, y], 1)[0] <= 0:
            return False
        for (u, v), (dx, dy) in zip(image, edges, strict=True):
            a, b, c = dy, -dx, dx * v - dy * u
            weights = [a * x, a * y, a, b * x, b * y, b, c * x, c * y]
            if bounds.range_of(weights, c)[1] > 0:
                return False
    return True


def footprints(root: Path, originals: list[Record], tile_mm: int) -> dict[str, Record]:
    source = root / "footprints.json"
    if not source.is_file():
        return {}
    by_view = {row["view"]: row for row in originals}
    certificates = {}
    for photo in read_json(source)["photos"]:
        view = photo["view"]
        if view not in by_view:
            continue
        record = by_view[view]
        path = root / record["path"]
        if (
            photo["sha256"] != record["sha256"]
            or sha(path.read_bytes()) != record["sha256"]
        ):
            raise ValueError("Photo footprint marks do not bind to the selected RGB.")
        with Image.open(path) as image:
            size = image.size
        refs = photo["tile_crossings"]
        bounds = FloorBounds.fit(refs, [photo["error_px"]] * len(refs))

        for patch in photo["patches"]:
            polygon = checked_polygon(patch["pixel_polygon"], size)
            rectangle = tuple(patch["rectangle_mm"])
            if not within(bounds, rectangle, polygon, tile_mm):
                continue
            name = patch["id"]
            if name in certificates:
                raise ValueError(f"Duplicate photo footprint {name}.")
            certificates[name] = {
                "view": view,
                "rectangle_mm": list(rectangle),
                "sha256": photo["sha256"],
                "annotation_sha256": sha(source.read_bytes()),
                "scope": patch["scope"],
                "vacated_by": patch.get("cart"),
                "turn_center_mm": patch.get("turn_center_mm"),
            }
    return certificates
