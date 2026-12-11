"""Single-view measurements on a square floor grid, in units of one tile."""

from dataclasses import dataclass
from itertools import product

import numpy as np


@dataclass(frozen=True)
class TileCamera:
    floor: np.ndarray
    up: np.ndarray

    @classmethod
    def from_floor(cls, floor: np.ndarray, center: tuple[float, float]) -> "TileCamera":
        """Lift a tile-to-pixel map using centered square camera pixels."""
        point = np.asarray(center)
        a = floor[:2, 0] - point * floor[2, 0]
        b = floor[:2, 1] - point * floor[2, 1]
        focal_squared = -(a @ b) / (floor[2, 0] * floor[2, 1])
        if not np.isfinite(focal_squared) or focal_squared <= 0:
            raise ValueError(
                "The floor map does not constrain a physical focal length."
            )
        focal = np.sqrt(focal_squared)
        intrinsics = np.array([[focal, 0, point[0]], [0, focal, point[1]], [0, 0, 1]])
        a, b = np.linalg.solve(intrinsics, floor)[:, :2].T
        ratio = np.linalg.norm(a) / np.linalg.norm(b)
        if not 0.93 <= ratio <= 1.07:
            raise ValueError("The floor map disagrees with square tile dimensions.")
        up = (
            intrinsics @ np.cross(a, b) / np.sqrt(np.linalg.norm(a) * np.linalg.norm(b))
        )
        # Orient the vertical coordinate toward the top of the image.
        ref = floor @ [2, 2, 1]
        if (up[1] * ref[2] - ref[1] * up[2]) > 0:
            up = -up
        return cls(floor, up)

    def on_plane(self, pixel: tuple[float, float], height: float = 0) -> np.ndarray:
        mapping = self.floor.copy()
        mapping[:, 2] += height * self.up
        point = np.linalg.solve(mapping, [*pixel, 1])
        return point[:2] / point[2]

    def coordinate_band(
        self,
        pixel: tuple[float, float],
        axis: int,
        heights: tuple[float, ...],
        radius: float,
    ) -> tuple[float, float]:
        """Bound one plane coordinate over the annotated pixel square."""
        if radius < 0:
            raise ValueError("Pixel uncertainty must be nonnegative.")
        u, v = pixel
        values = [
            self.on_plane((u + du, v + dv), height)[axis]
            for du, dv, height in product((-radius, radius), (-radius, radius), heights)
        ]
        return float(min(values)), float(max(values))

    def rise(
        self, foot: tuple[float, float], top: tuple[float, float]
    ) -> tuple[float, float]:
        """Return the height and reprojection residual of a vertical segment."""
        base = self.floor @ [*self.on_plane(foot), 1]
        u, v = top
        direction = self.up[:2] - [u * self.up[2], v * self.up[2]]
        offset = np.array([u * base[2], v * base[2]]) - base[:2]
        height = (direction @ offset) / (direction @ direction)
        projected = base + height * self.up
        residual = np.linalg.norm(projected[:2] / projected[2] - top)
        return float(height), float(residual)


def grid_intersections(
    first: list[tuple[int, int, int, int]], second: list[tuple[int, int, int, int]]
) -> list[list[float]]:
    lines_a, lines_b = (
        [np.cross([*line[:2], 1], [*line[2:], 1]) for line in lines]
        for lines in (first, second)
    )
    pairs = []
    for i, a in enumerate(lines_a):
        for j, b in enumerate(lines_b):
            point = np.cross(a, b)
            u, v = point[:2] / point[2]
            pairs.append([float(u), float(v), i, j])
    return pairs


def ground_map(pairs: list[list[float]]) -> tuple[np.ndarray, float]:
    measurements = np.asarray(pairs, dtype=float)
    pixels, tiles = measurements[:, :2], measurements[:, 2:]
    u, v = (pixels / 1000).T
    xy1 = np.stack((u, v, np.ones(len(u))), axis=1)
    zeros = np.zeros_like(xy1)
    x, y = tiles.T
    design = np.concatenate(
        (
            np.column_stack((xy1, zeros, -x * u, -x * v)),
            np.column_stack((zeros, xy1, -y * u, -y * v)),
        )
    )
    values, _, rank, _ = np.linalg.lstsq(design, np.r_[x, y], rcond=None)
    if rank != 8:
        raise ValueError("Image correspondences do not constrain the floor mapping.")
    transform = np.r_[values, 1.0].reshape((3, 3))
    residual = np.linalg.norm(on_floor(pixels, transform) - tiles, axis=1)
    return transform, float(max(residual))


def on_floor(pixels: np.ndarray, transform: np.ndarray) -> np.ndarray:
    homogeneous = np.column_stack((np.asarray(pixels) / 1000, np.ones(len(pixels))))
    result = homogeneous @ transform.T
    return result[:, :2] / result[:, 2:]
