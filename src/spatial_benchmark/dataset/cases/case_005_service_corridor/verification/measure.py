"""Bound ground-plane comparisons from dressed RGB annotations.

Units are millitiles. Camera poses, nominal object dimensions, and depth maps
are deliberately absent from the source measurement inputs.
"""

from itertools import product
from pathlib import Path

import numpy as np
from PIL import Image

from spatial_benchmark.dataset.artifacts import read_json, sha
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.packets.originals import original_images
from spatial_benchmark.verification.evidence.floor_bounds import FloorBounds, span
from spatial_benchmark.verification.evidence.metrology import grid_intersections

LINE_MARK_CORNERS = np.array(list(product((-1, 1), repeat=8))).reshape(-1, 4, 2)


def visible_grid(
    shot: Record, size: tuple[int, int]
) -> tuple[list[list[float]], list[float]]:
    grid = grid_intersections(shot["columns"], shot["rows"])
    points, errors = [], []
    for u, v, column, row in grid:
        if not (0 <= u < size[0] and 0 <= v < size[1]):
            continue

        line_marks = np.array([shot["columns"][column], shot["rows"][row]]).reshape(
            4, 2
        )
        corners = line_marks + LINE_MARK_CORNERS * shot.get("seam_mark_error_px", 1.5)
        homogeneous = np.concatenate((corners, np.ones((len(corners), 4, 1))), axis=2)
        crossings = np.cross(
            np.cross(homogeneous[:, 0], homogeneous[:, 1]),
            np.cross(homogeneous[:, 2], homogeneous[:, 3]),
        )
        depths = crossings[:, 2]
        if depths.min() <= 0 <= depths.max():
            continue
        pixels = crossings[:, :2] / depths[:, None]
        error = float(np.abs(pixels - [u, v]).max())
        points.append([u, v, column, row])
        errors.append(max(shot["grid_error_px"], error))

    return points, errors


def measurements(root: Path) -> Record:
    annotation = root / "observations.json"
    if not annotation.is_file():
        return {"kind": "unannotated", "measurements": {}}
    document = read_json(annotation)
    images = {
        item["path"]: item
        for variant in original_images(root).values()
        for item in variant
    }
    measured = {}
    for shot in document["views"]:
        path = shot["path"]
        if path not in images:
            continue
        if shot["sha256"] != images[path]["sha256"]:
            raise ValueError(f"Measurement does not bind the selected original: {path}")
        with Image.open(root / path) as image:
            if "tile_crossings" in shot:
                grid = shot["tile_crossings"]
                if any(
                    not (0 <= u < image.width and 0 <= v < image.height)
                    for u, v, _, _ in grid
                ):
                    raise ValueError("A tile crossing lies outside its photograph.")
                errors = [shot["grid_error_px"]] * len(grid)
            else:
                grid, errors = visible_grid(shot, image.size)
        bounds = FloorBounds.fit(grid, errors)
        for quantity in shot["readouts"]:
            first, second = quantity["points"]
            axis = quantity["axis"]
            radius = quantity["error_px"]
            try:
                if quantity.get("aligned"):
                    band = bounds.aligned_span(first, second, axis, radius)
                else:
                    left = bounds.ground_band(first, radius)[axis]
                    right = bounds.ground_band(second, radius)[axis]
                    band = span(left, right)
            except ValueError as error:
                measured[quantity["id"]] = {
                    "status": "unresolved",
                    "reason": str(error),
                    "path": path,
                }
                continue
            measured[quantity["id"]] = {
                "status": "bounded",
                "band": band,
                "aligned": quantity.get("aligned", False),
                "points_px": [first, second],
                "endpoint_error_px": radius,
                "grid_error_px": [round(min(errors), 3), round(max(errors), 3)],
                "grid_residual_tiles": round(bounds.calibration_residual, 5),
                "path": path,
                "sha256": shot["sha256"],
                "scope": quantity["scope"],
            }
    return {
        "kind": "corridor_rgb_intervals",
        "unit": "millitile",
        "observations_sha256": sha(annotation.read_bytes()),
        "measurements": measured,
    }
