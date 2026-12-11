"""Calibrated, cropped physical rooms with independently read floor and elevation marks."""

from collections.abc import Callable
from copy import deepcopy
from dataclasses import replace
from math import hypot
from pathlib import Path

from spatial_benchmark.verification.recipe import Recipe

from .spec import Record
from .survey_exhibit.exhibit import CREAM, INK, ORIGIN, UNIT, Color, Plate, Point2
from .survey_exhibit.exhibit import create_case as create_room_case
from .survey_exhibit.exhibit import create_recipe as exhibit_recipe
from .survey_exhibit.exhibit import source as read_exhibit

__all__ = ["Survey", "create_room_case", "create_room_recipe"]

STONE = (166, 156, 139)
WOOD = (135, 99, 67)
STEEL = (69, 103, 119)
RUST = (164, 94, 73)
TEAL = (83, 137, 125)
IVORY = (241, 227, 185)
BRASS = (201, 156, 67)


class Survey:
    """Build a single orthographic observation in consistent physical tick units."""

    def __init__(
        self,
        title: str,
        bounds: tuple[float, float, float, float],
        *,
        theme: str = "limestone",
    ) -> None:
        self.plate = Plate(title)
        self.x0, self.x1, self.y0, self.y1 = bounds
        self.cx = (self.x0 + self.x1) / 2
        self.cy = (self.y0 + self.y1) / 2
        self.scale = min(13.8 / (self.x1 - self.x0), 8.2 / (self.y1 - self.y0))
        self.plate.width = max(9, (self.x1 - self.x0) * self.scale + 2.12)
        self.plate.height = max(6, (self.y1 - self.y0) * self.scale + 1.5)
        floor = {
            "limestone": (170, 166, 149),
            "clay": (151, 125, 105),
            "slate": (119, 135, 141),
            "linen": (166, 159, 143),
        }[theme]
        self.plate.rect(
            (0, 0),
            (self.plate.width - 0.37, self.plate.height - 0.37),
            floor,
            depth=0.16,
            z=0.13,
        )
        self.refs: dict[tuple[str, int], tuple[str, str, int, int]] = {}
        self._clutter(theme)

    def xy(self, x: float, y: float) -> Point2:
        return ((x - self.cx) * self.scale, (y - self.cy) * self.scale)

    def _clutter(self, theme: str) -> None:
        x = self.plate.width / 2 - 0.5
        y = self.plate.height / 2 - 0.57
        colors = {
            "limestone": (WOOD, (111, 104, 92)),
            "clay": ((111, 111, 93), STONE),
            "slate": (WOOD, RUST),
            "linen": (STEEL, WOOD),
        }
        for i, (dx, dy) in enumerate(((-x, -y), (x, y))):
            hue = colors[theme][i]
            self.plate.rect((dx, dy), (0.52, 0.62), hue, depth=0.77, z=0.61)
            self.plate.rect((dx, dy), (0.57, 0.66), hue, depth=0.06, z=1.03)
            for j, radius in enumerate((0.065, 0.09, 0.11)):
                self.plate.disk(
                    (dx - 0.16 + 0.17 * j, dy + 0.095 * (-1) ** j),
                    radius,
                    (144 + 12 * j, 114 + 9 * j, 71 + 13 * j),
                    z=1.09 + 0.02 * j,
                )

    def axis(self, axis: str, low: int, high: int, *, values_per_tick: int = 1) -> None:
        a, b = low / values_per_tick, high / values_per_tick
        key = f"{axis}{values_per_tick}"
        perpendicular = (
            self.y0 - 0.5 / self.scale if axis == "x" else self.x0 - 0.55 / self.scale
        )

        def pos(t: float) -> Point2:
            return (
                self.xy(t, perpendicular) if axis == "x" else self.xy(perpendicular, t)
            )

        self.plate.strip(pos(a), pos(b), INK, width=0.025, z=0.233)
        for index in range(low, high + 1):
            if index % values_per_tick:
                continue
            x, y = pos(index / values_per_tick)
            ex, ey = (0.062, 0.14) if axis == "x" else (0.14, 0.062)
            self.plate.rect((x, y), (ex, ey), CREAM, depth=0.01, z=0.238)
        self.plate.stud(key + "a", pos(a), ORIGIN, radius=0.091, z=1.21)
        self.plate.stud(key + "b", pos(b), UNIT, radius=0.091, z=1.21)
        offset = (0, -0.18) if axis == "x" else (-0.22, 0)
        for point, reading in ((pos(a), a), (pos(b), b)):
            self.plate.label(
                tuple(a + b for a, b in zip(point, offset, strict=True)),
                f"{reading:g}",
                size=0.22,
            )
        self.refs[(axis, values_per_tick)] = (key + "a", key + "b", high - low, low)

    def mark(
        self,
        station: str,
        at: Point2,
        *,
        color: Color = IVORY,
        label: str | None = None,
        size: float = 0.117,
        z: float = 0.35,
        label_offset: Point2 = (0.23, 0.23),
    ) -> None:
        x, y = self.xy(*at)
        self.plate.stud(station, (x, y), color, radius=size, z=z)
        if label:
            self.plate.label(
                (x + label_offset[0], y + label_offset[1]), label, size=0.29, z=z + 0.08
            )

    def read(
        self, key: str, station: str, axis: str, value: int, *, ticks: int = 1
    ) -> None:
        low, high, units, start = self.refs[(axis, ticks)]
        self.plate.measuring(
            key, station, low, high, axis=axis, units=units, value=value - start
        )
        self.plate.measurements[key]["start"] = start

    def text(
        self, at: Point2, label: str, *, size: float = 0.30, z: float = 0.32
    ) -> None:
        self.plate.label(self.xy(*at), label, size=size, z=z)

    def rect(
        self,
        at: Point2,
        size: Point2,
        color: Color,
        *,
        height: float = 0.055,
        foot: float = 0.235,
    ) -> None:
        self.plate.rect(
            self.xy(*at),
            tuple(s * self.scale for s in size),
            color,
            depth=height,
            z=foot + height / 2,
        )

    def segment(
        self,
        start: Point2,
        end: Point2,
        color: Color,
        *,
        width: float = 0.19,
        height: float = 0.25,
        flush: bool = False,
    ) -> None:
        self.plate.strip(
            self.xy(*start), self.xy(*end), color, width=width, z=height, flush=flush
        )

    def wall(
        self,
        start: Point2,
        end: Point2,
        color: Color,
        *,
        thickness: float = 0.23,
        height: float = 0.7,
    ) -> None:
        """Construct an axis-aligned vertical furniture or partition segment."""
        if start[0] == end[0]:
            size = thickness / self.scale, abs(end[1] - start[1])
        elif start[1] == end[1]:
            size = abs(end[0] - start[0]), thickness / self.scale
        else:
            raise ValueError("Use a panel strip for oblique screens.")
        self.rect(
            ((start[0] + end[0]) / 2, (start[1] + end[1]) / 2),
            size,
            color,
            height=height,
        )

    def arrow(self, start: Point2, end: Point2, color: Color) -> None:
        self.segment(start, end, color, width=0.052, height=0.46)
        dx, dy = end[0] - start[0], end[1] - start[1]
        length = hypot(dx, dy)
        u, v = dx / length, dy / length
        for side in (-1, 1):
            back = (
                end[0] - 0.19 * u + side * 0.10 * v,
                end[1] - 0.19 * v - side * 0.10 * u,
            )
            self.segment(end, back, color, width=0.052, height=0.46)

    def accent(self, at: Point2, color: Color, *, radius: float = 0.19) -> None:
        self.plate.disk(self.xy(*at), radius, color, z=0.265)


def create_room_recipe(
    *,
    prefix: str,
    query: str,
    read_count: int,
    lean: Path,
    multiple: bool,
    controls: dict[str, tuple[dict[str, int], str]],
    categorical: Callable[[list[Record], Record], dict[str, int]] | None = None,
) -> Recipe:
    """Shift a local physical ruler's zero while preserving image-derived readings."""
    recipe = exhibit_recipe(
        prefix=prefix,
        query=query,
        read_count=read_count,
        lean=lean,
        multiple=multiple,
        controls=controls,
        categorical=categorical,
    )

    def source(root: Path, geometry: Record, world: Record) -> Record:
        local = deepcopy(geometry)
        for record in local["worlds"].values():
            for plate in record["plates"]:
                for key, measurement in plate["measurements"].items():
                    record["witness"][key] -= measurement.get("start", 0)
        measured = read_exhibit(root, local, world, read_count, categorical)
        for variant, reading in measured.items():
            for plate in geometry["worlds"][variant]["plates"]:
                for key, measurement in plate["measurements"].items():
                    start = measurement.get("start", 0)
                    row = reading["measurement"][key]
                    row["value"] += start
                    row["grid_interval"] = [
                        round(value + start, 6) for value in row["grid_interval"]
                    ]
        return measured

    return replace(recipe, source=source)
