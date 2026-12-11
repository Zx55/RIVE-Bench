"""Bind classifications and bounded floor readings to the original RGB images."""

from itertools import product
from math import ceil, floor
from pathlib import Path

import numpy as np
from PIL import Image

from spatial_benchmark.dataset.artifacts import read_json, sha
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.verification.evidence.floor_bounds import (
    FloorBounds,
)
from spatial_benchmark.dataset.packets.originals import original_images


UNITS_PER_TILE = 45_000


def patch(image: np.ndarray, point: list[int], radius: int = 2) -> np.ndarray:
    x, y = point
    if (
        not radius <= x < image.shape[1] - radius
        or not radius <= y < image.shape[0] - radius
    ):
        raise ValueError(f"An annotation at {point} lies outside its photograph.")
    return image[y - radius : y + radius + 1, x - radius : x + radius + 1].mean(
        axis=(0, 1)
    )


def verify_registration(image: np.ndarray, shot: Record) -> None:
    left = patch(image, shot["left_stile_px"])
    right = patch(image, shot["right_stile_px"])
    if left[0] - left[2] < 35 or abs(right[0] - right[2]) > 26:
        raise ValueError(
            "The marked end stiles do not register the cabinet orientation."
        )
    if len(shot["door_dividers_px"]) != 3:
        raise ValueError("The image must register the three door dividers.")
    xs = [shot["left_stile_px"][0]]
    for point in shot["door_dividers_px"]:
        patch(image, point)
        xs.append(point[0])
    xs.append(shot["right_stile_px"][0])
    if xs != sorted(set(xs)):
        raise ValueError("The door dividers do not preserve left-to-right order.")


def cap_reading(image: np.ndarray, shot: Record) -> list[bool]:
    readings = []
    if len(shot["caps"]) != 4:
        raise ValueError("Every cap needs a bay reading.")
    for cap in shot["caps"]:
        r, _, b = patch(image, cap["witness_px"])
        if cap["value"] not in {"blue", "ivory"}:
            raise ValueError("Cap readings must name the visible cap color.")
        blue = cap["value"] == "blue"
        if (blue and b - r < 50) or (not blue and abs(r - b) > 24):
            raise ValueError(
                "The annotated cap witness is inconsistent with its color."
            )
        readings.append(blue)
    return readings


def handle_reading(image: np.ndarray, shot: Record) -> list[bool]:
    readings = []
    if len(shot["handles"]) != 4:
        raise ValueError("Every pull needs a bay reading.")
    for handle in shot["handles"]:
        center = patch(image, handle["center_px"]).mean()
        upper = patch(image, handle["upper_px"]).mean()
        if handle["value"] not in {"loop", "bar"}:
            raise ValueError("Handle readings must name the observed pull shape.")
        loop = handle["value"] == "loop"
        if (loop and upper - center < 16) or (not loop and center - upper < 25):
            raise ValueError(
                "The annotated pull profile is inconsistent with its image."
            )
        readings.append(loop)
    return readings


def bounded_edges(bounds: FloorBounds, disk: Record) -> Record:
    x0, y0, x1, y1 = disk["outer_box_px"]
    projected = [
        bounds.ground_band(list(point), 1.0) for point in product((x0, x1), (y0, y1))
    ]
    tile_x, tile_y = bounds.tile_origin
    if max(y[1] for _, y in projected) + tile_y >= 0:
        raise ValueError("A marked disk is not bounded wholly ahead of the cabinet.")
    outer_low = min(x[0] for x, _ in projected)
    outer_high = max(x[1] for x, _ in projected)
    inner_left, inner_right = (
        bounds.ground_band(point, disk["witness_error_px"])[0]
        for point in disk["inside_witnesses_px"]
    )
    return {
        "left": [
            floor(UNITS_PER_TILE * (outer_low + tile_x)),
            ceil(UNITS_PER_TILE * (inner_left[1] + tile_x)),
        ],
        "right": [
            floor(UNITS_PER_TILE * (inner_right[0] + tile_x)),
            ceil(UNITS_PER_TILE * (outer_high + tile_x)),
        ],
    }


def floor_reading(image: np.ndarray, shot: Record) -> Record:
    grid = shot["grout_intersections"]
    for u, v, _, _ in grid:
        patch(image, [u, v])
    bounds = FloorBounds.fit(grid, [shot["grid_error_px"]] * len(grid))
    if bounds.calibration_residual > 0.03:
        raise ValueError(
            "The original grout marks do not form a stable floor registration."
        )

    colors = image.astype(np.int16)
    orange = (colors[:, :, 0] - colors[:, :, 1] > 18) & (
        colors[:, :, 1] - colors[:, :, 2] > 17
    )
    orange[:140] = False
    captured = np.zeros_like(orange)
    edges = {}
    if set(shot["disks"]) != set("ABCD"):
        raise ValueError("The four floor marker labels need separate observations.")
    for label, disk in shot["disks"].items():
        x0, y0, x1, y1 = disk["outer_box_px"]
        if not (0 < x0 < x1 < image.shape[1] and 140 < y0 < y1 < image.shape[0]):
            raise ValueError(
                f"The floor box for marker {label} is outside its original."
            )
        captured[y0 : y1 + 1, x0 : x1 + 1] = True
        for point in disk["inside_witnesses_px"]:
            r, g, b = patch(image, point)
            if r - g < 20 or g - b < 21:
                raise ValueError(
                    f"An inner witness for marker {label} misses the disk."
                )
        if not orange[y0 : y1 + 1, x0 : x1 + 1].any():
            raise ValueError(
                f"The box for marker {label} does not enclose a visible disk."
            )
        edges[label] = bounded_edges(bounds, disk)

    if np.any(orange & ~captured):
        raise ValueError("Visible marker pixels leave the four annotated disk boxes.")

    positions = shot["bay_center_seam_ids"]
    if positions != [-3, -1, 1, 3] or not 0 < shot["bay_alignment_error_tiles"] <= 0.08:
        raise ValueError(
            "The four bay center grout seams need ordered, bounded registration."
        )
    error = ceil(shot["bay_alignment_error_tiles"] * UNITS_PER_TILE)
    lane_bands = [
        [index * UNITS_PER_TILE - error, index * UNITS_PER_TILE + error]
        for index in positions
    ]
    return {"lane_bands": lane_bands, "marker_edges": edges}


def read_sources(root: Path) -> Record:
    annotation = root / "observations.json"
    if not annotation.is_file():
        return {"readings": {}}

    originals = original_images(root)
    evidence = read_json(annotation)
    readings = {}
    for variant, shots in evidence["variants"].items():
        ordered = originals[variant]
        if [item["view"] for item in ordered] != [1, 2, 3] or len(shots) != 3:
            raise ValueError(
                "The reviewed source needs three originals in question order."
            )
        merged = {}
        for index, (mark, record) in enumerate(zip(shots, ordered, strict=True), 1):
            if mark["sha256"] != record["sha256"] or mark["path"] != record["path"]:
                raise ValueError(
                    "An observation refers to another selected photograph."
                )
            with Image.open(root / record["path"]) as image:
                pixels = np.asarray(image.convert("RGB"))
            verify_registration(pixels, mark)
            if index == 1:
                merged["blue_caps"] = cap_reading(pixels, mark)
            elif index == 2:
                merged["round_handles"] = handle_reading(pixels, mark)
            else:
                merged.update(floor_reading(pixels, mark))
        readings[variant] = merged

    return {
        "kind": "original_rgb_cap_handle_and_floor_clamps",
        "observations_sha256": sha(annotation.read_bytes()),
        "units_per_tile": UNITS_PER_TILE,
        "readings": readings,
    }
