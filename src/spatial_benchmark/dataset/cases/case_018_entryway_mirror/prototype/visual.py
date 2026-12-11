"""Entryway visual prototype profile for the reviewed source camera rig."""

from spatial_benchmark.dataset.case import RenderPreset

RESOLUTION = (1120, 756)
PRESET = RenderPreset(*RESOLUTION, samples=8, threads=16)
