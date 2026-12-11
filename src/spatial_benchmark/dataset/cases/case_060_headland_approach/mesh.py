"""Build material-tagged planar and cylindrical meshes for the CPU render."""

from collections.abc import Sequence
from dataclasses import dataclass, field
from math import cos, pi, sin

import numpy as np

Vec3 = tuple[float, float, float]
RGB = tuple[int, int, int]


@dataclass
class Surface:
    vertices: list[Vec3]
    polygons: list[tuple[int, ...]]
    color: RGB
    stable: bool
    smooth: bool = False


@dataclass
class Scene:
    surfaces: list[Surface] = field(default_factory=list)
    stable: bool = True

    def put_face(self, points: list[Vec3], color: RGB) -> None:
        self.surfaces.append(
            Surface(points, [tuple(range(len(points)))], color, self.stable)
        )

    def prism(self, low: list[Vec3], high: list[Vec3], color: RGB) -> None:
        count = len(low)
        top = tuple(range(count, 2 * count))
        bottom = tuple(range(count - 1, -1, -1))
        faces = [bottom, top]
        for index in range(count):
            end = (index + 1) % count
            faces.append((index, end, end + count, index + count))
        self.surfaces.append(Surface(low + high, faces, color, self.stable))

    def box(self, center: Vec3, size: Vec3, color: RGB, turn: float = 0.0) -> None:
        verts = [
            tuple(p + q * s / 2 for p, q, s in zip(center, corner, size, strict=True))
            for corner in (
                (-1, -1, -1),
                (1, -1, -1),
                (1, 1, -1),
                (-1, 1, -1),
                (-1, -1, 1),
                (1, -1, 1),
                (1, 1, 1),
                (-1, 1, 1),
            )
        ]
        if turn:
            x, y, _ = center
            c, s = cos(turn), sin(turn)
            verts = [
                (x + c * (u - x) - s * (v - y), y + s * (u - x) + c * (v - y), z)
                for u, v, z in verts
            ]
        faces = [
            (0, 3, 2, 1),
            (4, 5, 6, 7),
            (0, 1, 5, 4),
            (1, 2, 6, 5),
            (2, 3, 7, 6),
            (3, 0, 4, 7),
        ]
        self.surfaces.append(Surface(verts, faces, color, self.stable))

    def cylinder(
        self,
        start: Sequence[float],
        end: Sequence[float],
        radius: float,
        color: RGB,
        count: int = 36,
    ) -> None:
        a, b = np.array(start), np.array(end)
        direction = unit(b - a)
        helper = np.array((0, 0, 1)) if abs(direction[2]) < 0.9 else np.array((0, 1, 0))
        first = unit(np.cross(direction, helper))
        second = np.cross(direction, first)
        points = [
            radius
            * (cos(i * 2 * pi / count) * first + sin(i * 2 * pi / count) * second)
            for i in range(count)
        ]
        world = [tuple(offset + p) for offset in (a, b) for p in points]
        faces = [tuple(reversed(range(count))), tuple(range(count, 2 * count))]
        for i in range(count):
            j = (i + 1) % count
            faces.append((i, j, j + count, i + count))
        self.surfaces.append(Surface(world, faces, color, self.stable, smooth=True))


def unit(vector: np.ndarray) -> np.ndarray:
    return vector / np.linalg.norm(vector)
