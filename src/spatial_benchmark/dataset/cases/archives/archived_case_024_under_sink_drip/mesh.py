"""Small polygon surface builder for an interlocked cabinet assembly."""

import math
from typing import Self

import numpy as np

Point = tuple[float, float, float]


def normalize(vector: np.ndarray) -> np.ndarray:
    return vector / np.linalg.norm(vector)


class Surfaces:
    def __init__(self: Self) -> None:
        self.faces: list[tuple[list[Point], str, str]] = []
        self.section = "Architecture"

    def face(self: Self, points: list[Point], color: str) -> None:
        self.faces.append((points, color, self.section))

    def solid(self: Self, points: list[Point], color: str) -> None:
        for indices in [
            (0, 3, 2, 1),
            (0, 1, 5, 4),
            (1, 2, 6, 5),
            (2, 3, 7, 6),
            (3, 0, 4, 7),
            (4, 5, 6, 7),
        ]:
            self.face([points[index] for index in indices], color)

    def box(
        self: Self,
        x0: float,
        x1: float,
        y0: float,
        y1: float,
        z0: float,
        z1: float,
        color: str,
    ) -> None:
        self.solid(
            [
                (x, y, z)
                for z in (z0, z1)
                for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))
            ],
            color,
        )

    def cylinder(
        self: Self,
        axis_center: Point,
        radius: float,
        length: float,
        color: str,
        axis: str = "z",
        sides: int = 32,
        rim_radius: float | None = None,
    ) -> None:
        x, y, z = axis_center

        def point(phi: float, h: float, r: float) -> Point:
            a, b = r * math.cos(phi), r * math.sin(phi)
            return (x + h, y + a, z + b) if axis == "x" else (x + a, y + b, z + h)

        phi = [math.tau * i / sides for i in range(sides)]
        low = [point(angle, -length / 2, radius) for angle in phi]
        high = [point(angle, length / 2, rim_radius or radius) for angle in phi]
        self.face(list(reversed(low)), color)
        self.face(high, color)
        for i in range(sides):
            j = (i + 1) % sides
            self.face([low[i], low[j], high[j], high[i]], color)

    def tube(
        self: Self, a: Point, b: Point, radius: float, color: str, sides: int = 10
    ) -> None:
        begin, end = np.asarray(a), np.asarray(b)
        direction = normalize(end - begin)
        tangent = normalize(
            np.cross(direction, [1, 0, 0] if abs(direction[0]) < 0.8 else [0, 1, 0])
        )
        bitangent = np.cross(direction, tangent)

        rings = []
        for endpoint in (begin, end):
            ring = []
            for i in range(sides):
                phi = math.tau * i / sides
                ring.append(
                    tuple(
                        endpoint
                        + radius * (math.cos(phi) * tangent + math.sin(phi) * bitangent)
                    )
                )
            rings.append(ring)
        low, high = rings
        self.face(low, color)
        self.face(high, color)
        for i in range(sides):
            j = (i + 1) % sides
            self.face([low[i], low[j], high[j], high[i]], color)
