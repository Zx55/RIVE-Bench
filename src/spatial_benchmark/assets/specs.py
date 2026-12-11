"""Renderer-independent references to shared surface and model assets."""

from dataclasses import dataclass


@dataclass(frozen=True)
class SurfaceFinish:
    slot: str
    asset: str
    size_m: float
    color_mix: float


@dataclass(frozen=True)
class ModelPlacement:
    asset: str
    xy: tuple[float, float]
    bounds: tuple[float, float, float]
    heading: float
