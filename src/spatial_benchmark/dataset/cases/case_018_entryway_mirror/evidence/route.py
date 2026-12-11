"""Measure an observer-to-target witness from registered original images."""

from itertools import product
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation

from spatial_benchmark.verification.evidence.metrology import TileCamera, ground_map


def metric_camera(grid: list[list[float]], center: tuple[float, float]) -> TileCamera:
    marks = np.asarray(grid, dtype=float)
    mapped, _ = ground_map(grid)
    floor = np.diag([1000, 1000, 1]) @ np.linalg.inv(mapped)
    principal = np.asarray(center)
    ab = floor[:2, :2] - principal[:, None] * floor[2, :2]
    focal_squared = -(ab[:, 0] @ ab[:, 1]) / (floor[2, 0] * floor[2, 1])
    if not np.isfinite(focal_squared) or focal_squared <= 0:
        raise ValueError("The grout marks do not determine a pinhole camera.")

    def intrinsics(focal: float) -> np.ndarray:
        return np.array([[focal, 0, center[0]], [0, focal, center[1]], [0, 0, 1]])

    focal = np.sqrt(focal_squared)
    extrinsics = np.linalg.solve(intrinsics(focal), floor)
    # Select the sign that places the annotated points in front of the eye.
    if np.mean(marks[:, 2:] @ extrinsics[2, :2] + extrinsics[2, 2]) < 0:
        extrinsics = -extrinsics
    a, b = extrinsics[:, :2].T
    scale = (np.linalg.norm(a) + np.linalg.norm(b)) / 2
    direction = np.column_stack((a / scale, b / scale, np.cross(a, b) / scale**2))
    rotation = Rotation.from_matrix(direction).as_rotvec()
    initial = [*rotation, *(extrinsics[:, 2] / scale), np.log(focal)]
    xy1 = np.column_stack((marks[:, 2:], np.ones(len(marks))))

    def project(params: np.ndarray) -> np.ndarray:
        rot = Rotation.from_rotvec(params[:3]).as_matrix()
        return intrinsics(np.exp(params[6])) @ np.column_stack(
            (rot[:, :2], params[3:6])
        )

    def residual(params: np.ndarray) -> np.ndarray:
        points = xy1 @ project(params).T
        return (points[:, :2] / points[:, 2:] - marks[:, :2]).ravel()

    fit = least_squares(residual, initial)
    if not fit.success or np.max(np.linalg.norm(fit.fun.reshape(-1, 2), axis=1)) > 5:
        raise ValueError("The visible tiles do not fit the metric camera.")
    return TileCamera.from_floor(project(fit.x), center)


def on_depth(
    camera: TileCamera, pixel: tuple[float, float], depth: float
) -> tuple[float, float]:
    floor = camera.floor
    plane = np.column_stack((floor[:, 0], camera.up, floor[:, 2] + depth * floor[:, 1]))
    hit = np.linalg.solve(plane, [*pixel, 1])
    return float(hit[0] / hit[2]), float(hit[1] / hit[2])


def pixel_camera(root: Path, view: dict[str, Any]) -> TileCamera:
    with Image.open(root / view["image"]) as image:
        center = (image.width / 2, image.height / 2)
    return metric_camera(view["grid"], center)


def target_box(
    camera: TileCamera,
    samples: list[list[float]],
    depth: list[float],
    radius: float,
    guard: float,
) -> list[list[float]]:
    readings = [
        on_depth(camera, (u + du, v + dv), y)
        for u, v in samples
        for du, dv, y in product((-radius, radius), (-radius, radius), depth)
    ]
    x, z = zip(*readings, strict=True)
    return [[min(x) - guard, max(x) + guard], depth, [min(z) - guard, max(z) + guard]]


def registration(
    mirror: TileCamera,
    profile: TileCamera,
    anchors: list[dict[str, Any]],
    tolerance: float,
) -> dict[str, Any]:
    """Check shared marks before using local floor grids as a single chart."""
    fitted = []
    for anchor in anchors:
        m, p = anchor["mirror"], anchor["profile"]
        offset = mirror.on_plane(m) - profile.on_plane(p)
        delta = mirror.on_plane(m, 1) - profile.on_plane(p, 1) - offset
        if delta @ delta < 1e-10:
            raise ValueError("The shared marks lack parallax for height registration.")
        fitted.append((anchor, offset, delta))

    def fit(
        anchor: dict[str, Any], offset: np.ndarray, delta: np.ndarray, shift: np.ndarray
    ) -> tuple[float, float]:
        shift_offset = offset - shift
        low, high = anchor["height"]
        height = float(np.clip(-(shift_offset @ delta) / (delta @ delta), low, high))
        return height, float(np.linalg.norm(shift_offset + height * delta))

    if len(fitted) < 2:
        raise ValueError("Register the mirror and terminal view with two shared marks.")
    matches = [
        [fit(*anchor, np.asarray(shift)) for anchor in fitted]
        for shift in product((-1, 0, 1), repeat=2)
    ]
    valid = [
        index
        for index, row in enumerate(matches)
        if all(error < tolerance for _, error in row)
    ]
    if valid != [4]:
        raise ValueError(
            "The shared marks do not give a unique local tile registration."
        )
    return {
        "anchors": [
            {"name": anchor["name"], "height_tiles": height, "residual_tiles": residual}
            for (anchor, _, _), (height, residual) in zip(
                fitted, matches[4], strict=True
            )
        ],
        "nearest_other_alignment_residual_tiles": min(
            max(error for _, error in row) for i, row in enumerate(matches) if i != 4
        ),
    }


def measure(root: Path, observation: dict[str, Any]) -> dict[str, Any]:
    views = observation["views"]
    cameras = {name: pixel_camera(root, view) for name, view in views.items()}
    outside = cameras["landing"]
    interior = cameras["profile"]
    mirror = cameras["mirror"]
    shared = registration(
        mirror, interior, observation["shared_marks"], observation["registration_guard"]
    )

    mat = np.asarray(
        [
            np.mean(
                [outside.on_plane(p, height) for p in views["landing"]["mat_corners"]],
                axis=0,
            )
            for height in observation["mat_top_height"]
        ]
    )
    mat_error = observation["mat_guard"]
    observer = [
        [float(min(axis) - mat_error), float(max(axis) + mat_error)] for axis in mat.T
    ]
    observer.append([observation["eye_height_tiles"]] * 2)
    door_edges = []
    door_heights = []
    door_depth = []
    for camera, mark in ((interior, views["profile"]), (outside, views["landing"])):
        feet = [camera.on_plane(pixel) for pixel in mark["threshold_edge"]]
        door_edges.append(sorted(float(point[0]) for point in feet))
        door_depth.extend(float(point[1]) for point in feet)
        height, residual = camera.rise(*mark["jamb_vertical"])
        if height <= 0 or residual > 5:
            raise ValueError("The marked jamb lacks a consistent vertical readout.")
        door_heights.append(height)
    width_guard = observation["jamb_guard"]
    left_edges, right_edges = zip(*door_edges, strict=True)
    jamb_agreement = max(abs(a - b) for a, b in (left_edges, right_edges))
    if jamb_agreement > observation["jamb_registration_guard"]:
        raise ValueError("The two views disagree on the matched jamb positions.")
    band = [
        observation["sill_upper"],
        min(door_heights) - observation["lintel_guard"],
    ]
    opening = [max(left_edges) + width_guard, min(right_edges) - width_guard]

    behind = [mirror.on_plane(p)[1] for p in views["mirror"]["back_wall_floor"]]
    depth = [
        float(
            min(behind)
            - observation["behind_floor_guard"]
            - observation["max_offset_from_wall"]
        ),
        float(
            max(behind)
            + observation["behind_floor_guard"]
            - observation["min_offset_from_wall"]
        ),
    ]
    certificates = {}
    for variant, samples in observation["target_pixels"].items():
        certificates[variant] = target_box(
            mirror,
            samples,
            depth,
            observation["target_pixel_radius"],
            observation["target_guard"],
        )

    if door_depth and min(door_depth) >= max(door_depth):
        raise ValueError("The doorway observations give no depth ordering.")
    return {
        "observer": observer,
        "registration": shared | {"jamb_residual_tiles": jamb_agreement},
        "doorway": {
            "aperture_x": opening,
            "blocked_left_until_x": min(left_edges) - width_guard,
            "clear_z": band,
            "faces_y": [min(door_depth), max(door_depth)],
        },
        "target": certificates,
        "clear_sections": observation["clear_sections"],
        "wall": observation["wall"],
    }
