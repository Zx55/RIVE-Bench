"""Measure a fixed-orientation clearance from annotated original RGB pixels."""

import argparse
import json
from itertools import pairwise
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image

from spatial_benchmark.dataset.artifacts import sha, write_json
from spatial_benchmark.verification.evidence.metrology import (
    TileCamera,
    grid_intersections,
    ground_map,
)


def camera(annotation: dict[str, Any], center: tuple[float, float]) -> TileCamera:
    floor, residual = ground_map(grid_intersections(*annotation["grout_lines"]))
    if residual > 0.1:
        raise ValueError(f"Ground grid fit exceeds 0.1 tile: {residual:.3f}")
    to_pixels = np.diag([1000, 1000, 1])
    return TileCamera.from_floor(to_pixels @ np.linalg.inv(floor), center)


def span(values: list[float], allowance: float) -> list[float]:
    return [float(min(values) - allowance), float(max(values) + allowance)]


def rim_depth_lower(
    camera: TileCamera, box: dict[str, Any], heights: list[float]
) -> float:
    axis = box["depth_axis"]
    radius = box["depth_pixel_radius"]
    rim = box["rim"]
    sides = []
    for start, end in ((rim[0], rim[3]), (rim[1], rim[2])):
        if camera.on_plane(end)[axis] < camera.on_plane(start)[axis]:
            start, end = end, start
        differences = []
        for height in heights:
            left = camera.coordinate_band(start, axis, (height,), radius)
            right = camera.coordinate_band(end, axis, (height,), radius)
            differences.append(right[0] - left[1])
        # In a horizontal plane these one-sided ray bounds are concave in height.
        sides.append(min(differences))
    return max(sides) - box["depth_systematic_allowance"]


def observed_line(
    camera: TileCamera,
    pixels: list[tuple[float, float]],
    heights: tuple[float, ...],
    radius: float,
    allowance: float,
) -> tuple[float, float]:
    readings = [camera.coordinate_band(pixel, 0, heights, radius) for pixel in pixels]
    # All marks sample the same depth plane. Retain the intersection of their bands.
    low = max(reading[0] - allowance for reading in readings)
    high = min(reading[1] + allowance for reading in readings)
    if low > high:
        raise ValueError("The marks disagree on a common depth plane.")
    return low, high


def capture_size(
    root: Path, images: list[dict[str, Any]], index: int
) -> tuple[int, int]:
    record = next((image for image in images if image["view"] == index), None)
    if record is None:
        raise ValueError(f"Missing original for camera {index}.")
    path = root / record["path"]
    if sha(path.read_bytes()) != record["sha256"]:
        raise ValueError(f"Original image changed: {path}")
    with Image.open(path) as image:
        return image.size


def pixel_span(
    endpoints: list[float], radius: float, image_length: int
) -> tuple[float, float]:
    first, last = endpoints
    if radius < 0 or not radius <= first < last <= image_length - radius:
        raise ValueError("Invalid pixel span or edge tolerance.")
    low = last - first - 2 * radius
    if low <= 0:
        raise ValueError("The observed edges do not delimit a positive span.")
    return low, last - first + 2 * radius


def side_depths(
    root: Path,
    manifest: dict[str, Any],
    side: dict[str, Any],
    opening_height: list[float],
) -> dict[str, tuple[list[float], list[float]]]:
    """Compare horizontal spans in an unpitched side view using one common scale."""
    depths = {}
    radius = side["edge_radius_px"]
    for variant, marks in side["marks"].items():
        width, height = capture_size(root, manifest[variant], side["index"])
        pixels_lo, pixels_hi = pixel_span(marks["leg_height_y"], radius, height)
        scale_lo, scale_hi = (
            opening_height[0] / pixels_hi,
            opening_height[1] / pixels_lo,
        )

        box_lo, box_hi = pixel_span(marks["bin_depth_x"], radius, width)
        bay_lo, bay_hi = pixel_span(marks["bay_depth_x"], radius, width)
        depths[variant] = (
            [box_lo * scale_lo, box_hi * scale_hi],
            [bay_lo * scale_lo, bay_hi * scale_hi],
        )
    return depths


def measure(root: Path, annotations: dict[str, Any]) -> dict[str, Any]:
    inputs = root / "inputs.json"
    manifest = json.loads(inputs.read_text())
    if annotations["inputs_sha256"] != sha(inputs.read_bytes()):
        raise ValueError("The annotated workbench packet has changed.")

    cameras = {}
    for role, view in annotations["views"].items():
        width, height = capture_size(root, manifest["base"], view["index"])
        center = (width / 2, height / 2)
        cameras[role] = camera(view, center)

    box = annotations["box"]
    bay = annotations["bay"]
    box_camera, bay_camera = (cameras[role] for role in ("bin", "stop"))
    box_rises = [box_camera.rise(*pair)[0] for pair in box["verticals"]]
    box_height = span(box_rises, box["vertical_allowance"])
    cycles = []
    for height in box_height:
        points = [box_camera.on_plane(pixel, height) for pixel in box["rim"]]
        cycles.append([np.linalg.norm(b - a) for a, b in pairwise(points + points[:1])])
    box_axes = []
    upper_allowances = box["rim_allowances"]
    lower_allowances = box.get("rim_lower_allowances", upper_allowances)
    for indices, lower, upper in zip(
        ((0, 2), (1, 3)), lower_allowances, upper_allowances, strict=True
    ):
        values = [edges[index] for edges in cycles for index in indices]
        box_axes.append([float(min(values) - lower), float(max(values) + upper)])
    box_axes.append(box_height)
    if "depth_pixel_radius" in box:
        box_axes[1][0] = max(
            box_axes[1][0], rim_depth_lower(box_camera, box, box_height)
        )

    bay_rises = [bay_camera.rise(*pair)[0] for pair in bay["verticals"]]
    bay_height = span(bay_rises, bay["vertical_allowance"])
    feet = [bay_camera.on_plane(pixel) for pixel in bay["front_feet"]]
    clear_width = abs(feet[1][1] - feet[0][1]) - bay["combined_leg_half_width"]
    width = span([clear_width], bay["width_allowance"])
    if "side_depth" in annotations:
        depths = side_depths(root, manifest, annotations["side_depth"], bay_height)
        bounds = {
            variant: {
                "box": [box_axes[0], bin_depth, box_height],
                "bay": [width, bay_depth, bay_height],
            }
            for variant, (bin_depth, bay_depth) in depths.items()
        }
        return annotations | {"bounds_tiles": bounds}

    front_positions = [foot[0] for foot in feet]
    front_low, front_high = span(front_positions, bay["front_position_allowance"])

    depth_radius = bay.get("depth_pixel_radius")
    if depth_radius is not None:
        front_limit, _ = observed_line(
            bay_camera,
            bay["front_lip"],
            tuple(bay_height),
            depth_radius,
            bay["front_lip_allowance"],
        )
    elif "front_lip" in bay:
        lip = [
            bay_camera.on_plane(pixel, height)[0]
            for pixel in bay["front_lip"]
            for height in bay_height
        ]
        front_limit = min(lip) - bay["front_lip_allowance"]
    else:
        front_limit = front_low - bay["front_overhang_upper"]

    bounds = {}
    for variant, pixels in bay["stop_base"].items():
        if depth_radius is not None:
            low, high = observed_line(
                bay_camera,
                pixels,
                (0.0,),
                depth_radius,
                bay["depth_allowance"],
            )
        else:
            stop = [bay_camera.on_plane(pixel)[0] for pixel in pixels]
            low, high = span(stop, bay["depth_allowance"])
        depth = [
            float(low - front_high),
            float(high - front_limit),
        ]
        bounds[variant] = {"box": box_axes, "bay": [width, depth, bay_height]}
    return annotations | {"bounds_tiles": bounds}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("annotations", type=Path)
    args = parser.parse_args()
    observations = measure(args.source, json.loads(args.annotations.read_text()))
    write_json(args.source / "observations.json", observations)


if __name__ == "__main__":
    main()
