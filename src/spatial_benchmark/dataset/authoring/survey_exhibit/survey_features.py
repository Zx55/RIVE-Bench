"""Physical tick scales for raster-grounded dimensions."""

from dataclasses import dataclass
from typing import Self

from .exhibit import INK, ORIGIN, UNIT, Color, Plate, Point2


@dataclass(frozen=True)
class Axis:
    """One marked, anchored strip alongside a surveyed component."""

    key: str
    axis: str
    start: float
    fixed: float
    pitch: float
    count: int

    def point(self: Self, value: int, other: float | None = None) -> Point2:
        varying = self.start + self.pitch * value
        at = self.fixed if other is None else other
        return (varying, at) if self.axis == "x" else (at, varying)

    def draw(self: Self, plate: Plate, *, z: float = 0.29) -> None:
        for i in range(self.count + 1):
            length = 0.26 if i % 2 == 0 else 0.15
            plate.strip(
                self.point(i, self.fixed - length),
                self.point(i, self.fixed + length / 2),
                INK,
                width=0.028,
                z=z - 0.048,
            )
        plate.stud(self.key + "0", self.point(0), ORIGIN, z=z)
        plate.stud(self.key + "n", self.point(self.count), UNIT, z=z)

    def read(
        self: Self,
        plate: Plate,
        field: str,
        value: int,
        other: float,
        color: Color,
        *,
        z: float = 0.31,
        radius: float = 0.13,
        marker: str | None = None,
    ) -> None:
        key = field if marker is None else marker
        if key not in plate.clues:
            plate.stud(key, self.point(value, other), color, radius=radius, z=z)
        plate.measuring(
            field,
            key,
            self.key + "0",
            self.key + "n",
            axis=self.axis,
            units=self.count,
            value=value,
        )
