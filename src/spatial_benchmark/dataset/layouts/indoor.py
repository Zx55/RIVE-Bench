"""Metric floor grids and framed openings shared by scene representations."""

from collections.abc import Iterator
from dataclasses import asdict, dataclass
from decimal import Decimal
from itertools import product
from typing import Any, Literal, Self

from spatial_benchmark.dataset.case import Point


@dataclass(frozen=True)
class TileGrid:
    spacing: float
    columns: range
    rows: range
    gap: float

    def origins(self: Self) -> Iterator[tuple[float, float]]:
        for column, row in product(self.columns, self.rows):
            yield (
                column * self.spacing + self.gap / 2,
                row * self.spacing + self.gap / 2,
            )

    def centres(self: Self) -> Iterator[tuple[float, float]]:
        for column, row in product(self.columns, self.rows):
            yield (column + 0.5) * self.spacing, (row + 0.5) * self.spacing


@dataclass(frozen=True)
class FramedOpening:
    jamb_centres: tuple[float, float]
    jamb_width: float
    bottom: float
    top: float
    depth: tuple[float, float]

    @property
    def clear_edges(self: Self) -> tuple[float, float]:
        left, right = self.jamb_centres
        half = Decimal(str(self.jamb_width)) / 2
        return float(Decimal(str(left)) + half), float(Decimal(str(right)) - half)

    def side_wall_spans(
        self: Self, outer_edges: tuple[float, float]
    ) -> tuple[tuple[float, float], tuple[float, float]]:
        left, right = self.jamb_centres
        return (outer_edges[0], left), (right, outer_edges[1])


@dataclass(frozen=True)
class Box:
    id: str
    center: Point
    size: Point
    kind: str = "furniture"

    @property
    def footprint(self: Self) -> tuple[tuple[float, float], tuple[float, float]]:
        x, y, _ = self.center
        width, depth, _ = self.size
        return (x - width / 2, y - depth / 2), (x + width / 2, y + depth / 2)


@dataclass(frozen=True)
class Region:
    id: str
    corners: tuple[tuple[float, float], tuple[float, float]]

    def floor(self: Self) -> Box:
        (left, bottom), (right, top) = self.corners
        return Box(
            f"{self.id}-floor",
            ((left + right) / 2, (bottom + top) / 2, -0.06),
            (right - left, top - bottom, 0.12),
            "floor",
        )


@dataclass(frozen=True)
class Partition:
    id: str
    axis: Literal["x", "y"]
    span: tuple[float, float]
    depth: tuple[float, float]
    opening: FramedOpening | None = None
    height: float = 2.75

    def boxes(self: Self) -> tuple[Box, ...]:
        def section(
            name: str, span: tuple[float, float], vertical: tuple[float, float]
        ) -> Box:
            along = sum(span) / 2
            across = sum(self.depth) / 2
            length = span[1] - span[0]
            thickness = self.depth[1] - self.depth[0]
            x, y = (along, across) if self.axis == "x" else (across, along)
            width, depth = (
                (length, thickness) if self.axis == "x" else (thickness, length)
            )
            if min(width, depth, vertical[1] - vertical[0]) <= 0:
                raise ValueError(f"Nonpositive wall section for {self.id}.")
            return Box(
                name,
                (x, y, sum(vertical) / 2),
                (width, depth, vertical[1] - vertical[0]),
                "wall",
            )

        if self.opening is None:
            return (section(self.id, self.span, (0, self.height)),)

        left, right = self.opening.clear_edges
        if not (self.span[0] < left < right < self.span[1]):
            raise ValueError(f"The opening must lie inside the partition {self.id}.")
        if (
            self.opening.depth != self.depth
            or not 0 <= self.opening.bottom < self.opening.top < self.height
        ):
            raise ValueError(f"Invalid opening height or depth for {self.id}.")
        parts = (
            section(f"{self.id}-start", (self.span[0], left), (0, self.height)),
            section(f"{self.id}-end", (right, self.span[1]), (0, self.height)),
            section(
                f"{self.id}-lintel", (left, right), (self.opening.top, self.height)
            ),
        )
        if self.opening.bottom == 0:
            return parts
        return (
            *parts,
            section(f"{self.id}-sill", (left, right), (0, self.opening.bottom)),
        )


@dataclass(frozen=True)
class FloorPlan:
    regions: tuple[Region, ...]
    partitions: tuple[Partition, ...]
    objects: tuple[Box, ...]

    def geometry(self: Self) -> dict[str, Any]:
        boxes = (
            *(region.floor() for region in self.regions),
            *(box for partition in self.partitions for box in partition.boxes()),
            *self.objects,
        )
        if len({box.id for box in boxes}) != len(boxes):
            raise ValueError("Geometry IDs must be unique within the floor plan.")
        return {
            "regions": [asdict(region) for region in self.regions],
            "partitions": [asdict(partition) for partition in self.partitions],
            "boxes": [asdict(box) for box in boxes],
        }
