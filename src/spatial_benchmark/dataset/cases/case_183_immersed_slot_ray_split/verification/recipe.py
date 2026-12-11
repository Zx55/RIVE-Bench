"""Bind the source measurements, checked state, and four option verdicts."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.service_scene import scene_recipe
from spatial_benchmark.dataset.cases.case_183_immersed_slot_ray_split.layout import (
    CONTROLS,
)

from .evidence import audit, decode

RECIPE = scene_recipe(
    prefix="immersed_slot_ray_split",
    query="immersed_slot_ray_split",
    count=4,
    multiple=True,
    lean=Path(__file__).resolve().parents[1] / "lean",
    controls=CONTROLS,
    decode=decode,
    audit=audit,
)
