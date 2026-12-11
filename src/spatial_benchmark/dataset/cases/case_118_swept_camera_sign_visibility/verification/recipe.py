"""Bind measured RGB geometry to Lean world and whole-sweep option verdicts."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.service_scene import scene_recipe
from spatial_benchmark.dataset.cases.case_118_swept_camera_sign_visibility.layout import (
    CASE_ID,
    CONTROLS,
)

from .evidence import audit, decode

RECIPE = scene_recipe(
    prefix=CASE_ID,
    query=CASE_ID,
    count=5,
    multiple=True,
    lean=Path(__file__).resolve().parents[1] / "lean",
    controls=CONTROLS,
    decode=decode,
    audit=audit,
)
