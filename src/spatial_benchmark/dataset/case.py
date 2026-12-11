"""Camera and render settings shared by benchmark cases."""

from dataclasses import dataclass
from typing import Self

INDOOR_TILE_M = 0.40
Point = tuple[float, float, float]
INSUFFICIENT = "Insufficient evidence"


@dataclass(frozen=True)
class View:
    id: int
    name: str
    eye: Point
    look_at: Point
    lens_mm: float
    filename: str | None = None

    @property
    def stem(self: Self) -> str:
        return self.filename or f"{self.id:02d}"


@dataclass(frozen=True)
class RenderPreset:
    width: int
    height: int
    samples: int
    threads: int
    background_clutter: bool = False


INDOOR_PRESETS = {
    "prototype": RenderPreset(720, 486, 8, 8),
    "realistic": RenderPreset(960, 648, 16, 8),
    "dressed": RenderPreset(960, 648, 16, 8, background_clutter=True),
}
