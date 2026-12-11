"""Bind two prong cabinet ports verdicts to the checked original images."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.service_scene import scene_recipe
from spatial_benchmark.dataset.cases.archives.archived_case_008_two_prong_cabinet_ports.layout import (
    CONTROLS,
    decode,
)

RECIPE = scene_recipe(
    prefix="two_prong_cabinet_ports",
    query="two_prong_cabinet_ports",
    count=3,
    multiple=False,
    lean=Path(__file__).resolve().parents[1] / "lean",
    controls=CONTROLS,
    decode=decode,
)
